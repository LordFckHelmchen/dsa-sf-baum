import subprocess

from dsa_sf_baum.version import build_version


def git(repo, *args):
    return subprocess.check_output(["git", *args], cwd=repo, text=True).strip()


def test_build_version_increments_with_commits(tmp_path):
    pyproject = tmp_path / "pyproject.toml"
    pyproject.write_text('[project]\nversion = "1.2.3"\n', encoding="utf-8")
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=tmp_path, check=True)
    subprocess.run(["git", "config", "user.name", "Test"], cwd=tmp_path, check=True)
    subprocess.run(["git", "config", "commit.gpgsign", "false"], cwd=tmp_path, check=True)
    subprocess.run(["git", "add", "pyproject.toml"], cwd=tmp_path, check=True)
    subprocess.run(["git", "commit", "-m", "initial"], cwd=tmp_path, check=True, capture_output=True)

    first_hash = git(tmp_path, "rev-parse", "--short=7", "HEAD")
    assert build_version(tmp_path) == f"1.2.3+1.{first_hash}"

    pyproject.write_text('[project]\nversion = "1.2.3"\n# second commit\n', encoding="utf-8")
    subprocess.run(["git", "add", "pyproject.toml"], cwd=tmp_path, check=True)
    subprocess.run(["git", "commit", "-m", "second"], cwd=tmp_path, check=True, capture_output=True)

    second_hash = git(tmp_path, "rev-parse", "--short=7", "HEAD")
    assert build_version(tmp_path) == f"1.2.3+2.{second_hash}"


def test_build_version_counts_commits_since_latest_tag(tmp_path):
    pyproject = tmp_path / "pyproject.toml"
    pyproject.write_text('[project]\nversion = "1.2.3"\n', encoding="utf-8")
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=tmp_path, check=True)
    subprocess.run(["git", "config", "user.name", "Test"], cwd=tmp_path, check=True)
    subprocess.run(["git", "config", "commit.gpgsign", "false"], cwd=tmp_path, check=True)
    subprocess.run(["git", "add", "pyproject.toml"], cwd=tmp_path, check=True)
    subprocess.run(["git", "commit", "-m", "initial"], cwd=tmp_path, check=True, capture_output=True)
    subprocess.run(["git", "tag", "v1.2.3"], cwd=tmp_path, check=True)

    first_hash = git(tmp_path, "rev-parse", "--short=7", "HEAD")
    assert build_version(tmp_path) == f"1.2.3+0.{first_hash}"

    pyproject.write_text('[project]\nversion = "1.2.3"\n# second commit\n', encoding="utf-8")
    subprocess.run(["git", "add", "pyproject.toml"], cwd=tmp_path, check=True)
    subprocess.run(["git", "commit", "-m", "second"], cwd=tmp_path, check=True, capture_output=True)

    second_hash = git(tmp_path, "rev-parse", "--short=7", "HEAD")
    assert build_version(tmp_path) == f"1.2.3+1.{second_hash}"


def test_build_version_falls_back_without_git_history(tmp_path):
    (tmp_path / "pyproject.toml").write_text('[project]\nversion = "1.2.3"\n', encoding="utf-8")
    assert build_version(tmp_path) == "1.2.3+local"
