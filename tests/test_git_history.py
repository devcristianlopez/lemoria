"""Tests for reading and recording the files a commit touched."""

from pathlib import Path

import pytest
from git import Actor, Repo

from database.models.commit import Commit
from database.models.file_record import FileRecord
from lemoria.git_history import CommitReader
from lemoria.git_service import GitService

AUTHOR = Actor("Ada", "ada@example.com")


def _init_repo(path: Path) -> Repo:
    """Create a repository with a fixed identity so commits are reproducible."""
    repo = Repo.init(path)
    with repo.config_writer() as config:
        config.set_value("user", "name", AUTHOR.name)
        config.set_value("user", "email", AUTHOR.email)
    return repo


def _commit(repo: Repo, message: str) -> None:
    """Stage every pending change and commit it."""
    repo.git.add(A=True)
    repo.index.commit(message, author=AUTHOR, committer=AUTHOR)


@pytest.fixture
def repo_with_two_commits(tmp_path: Path) -> Repo:
    """A repo whose second commit modifies one file and deletes another."""
    repo = _init_repo(tmp_path)
    (tmp_path / "keep.txt").write_text("one\ntwo\n", encoding="utf-8")
    (tmp_path / "gone.txt").write_text("old\n", encoding="utf-8")
    _commit(repo, "initial")

    (tmp_path / "keep.txt").write_text("one\ntwo\nthree\n", encoding="utf-8")
    (tmp_path / "gone.txt").unlink()
    _commit(repo, "second")
    return repo


class TestCommitFiles:
    """Test what the reader reports about the files of a commit."""

    def test_root_commit_reports_every_file_as_added(self, tmp_path: Path):
        repo = _init_repo(tmp_path)
        (tmp_path / "alpha.txt").write_text("one\ntwo\n", encoding="utf-8")
        (tmp_path / "beta.txt").write_text("three\n", encoding="utf-8")
        _commit(repo, "initial")

        meta = CommitReader(repo).history(limit=1)[0]

        assert [change.path for change in meta.files] == ["alpha.txt", "beta.txt"]
        assert {change.status for change in meta.files} == {"added"}
        assert all(change.additions > 0 for change in meta.files)
        assert meta.files[0].additions == 2
        assert meta.files[1].additions == 1

    def test_second_commit_reports_modified_and_deleted(self, repo_with_two_commits: Repo):
        meta = CommitReader(repo_with_two_commits).history(limit=1)[0]

        by_path = {change.path: change for change in meta.files}
        assert set(by_path) == {"keep.txt", "gone.txt"}
        assert by_path["keep.txt"].status == "modified"
        assert by_path["keep.txt"].additions == 1
        assert by_path["keep.txt"].deletions == 0
        assert by_path["gone.txt"].status == "deleted"
        assert by_path["gone.txt"].additions == 0
        assert by_path["gone.txt"].deletions == 1


class TestFileRecordSync:
    """Test persisting the files of each commit into the `files` table."""

    def test_sync_history_records_every_file(self, db_session, repo_with_two_commits: Repo):
        service = GitService(db_session)

        report = service.sync_history(CommitReader(repo_with_two_commits).history())

        assert report.files == 4
        assert db_session.query(FileRecord).count() == 4

        gone = (
            db_session.query(FileRecord)
            .filter(FileRecord.path == "gone.txt", FileRecord.status == "deleted")
            .one()
        )
        assert gone.additions == 0
        assert gone.deletions == 1

    def test_sync_history_is_idempotent_for_files(self, db_session, repo_with_two_commits: Repo):
        service = GitService(db_session)
        reader = CommitReader(repo_with_two_commits)

        first = service.sync_history(reader.history())
        rows = db_session.query(FileRecord).count()
        assert first.files == rows

        second = service.sync_history(reader.history())

        assert second.files == 0
        assert db_session.query(FileRecord).count() == rows

    def test_dry_run_writes_no_file_rows(self, db_session, repo_with_two_commits: Repo):
        service = GitService(db_session)

        report = service.sync_history(
            CommitReader(repo_with_two_commits).history(), dry_run=True
        )

        assert report.files == 4
        assert db_session.query(Commit).count() == 0
        assert db_session.query(FileRecord).count() == 0
