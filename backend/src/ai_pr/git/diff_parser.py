from dataclasses import dataclass
from typing import List, Optional
import re


@dataclass
class Hunk:
    """A single diff hunk."""
    old_start: int
    old_count: int
    new_start: int
    new_count: int
    lines: List[str]


@dataclass
class FileDiff:
    """A diff for a single file."""
    old_path: Optional[str]
    new_path: Optional[str]
    status: str  # "added", "modified", "deleted", "renamed"
    hunks: List[Hunk]

    @property
    def is_new(self) -> bool:
        return self.status == "added"

    @property
    def is_deleted(self) -> bool:
        return self.status == "deleted"


class DiffParser:
    """Parse git diff output."""

    @staticmethod
    def parse(diff_text: str) -> List[FileDiff]:
        """Parse a complete git diff string."""
        files: List[FileDiff] = []
        current_file: Optional[FileDiff] = None
        current_hunk: Optional[Hunk] = None

        lines = diff_text.splitlines()

        for line in lines:
            # New file starts
            if line.startswith("diff --git"):
                if current_file:
                    if current_hunk:
                        current_file.hunks.append(current_hunk)
                    files.append(current_file)

                current_file = FileDiff(
                    old_path=None,
                    new_path=None,
                    status="modified",
                    hunks=[]
                )
                current_hunk = None

            # File path
            elif line.startswith("--- "):
                if current_file:
                    path = line[4:]
                    if path == "/dev/null":
                        current_file.status = "added"
                    else:
                        current_file.old_path = path[2:] if path.startswith("a/") else path

            elif line.startswith("+++ "):
                if current_file:
                    path = line[4:]
                    if path == "/dev/null":
                        current_file.status = "deleted"
                    else:
                        current_file.new_path = path[2:] if path.startswith("b/") else path

            # File status
            elif line.startswith("new file"):
                if current_file:
                    current_file.status = "added"
            elif line.startswith("deleted file"):
                if current_file:
                    current_file.status = "deleted"
            elif line.startswith("rename from"):
                if current_file:
                    current_file.status = "renamed"
            elif line.startswith("rename to"):
                pass
            elif line.startswith("index "):
                pass

            # Hunk header
            elif line.startswith("@@"):
                if current_file:
                    if current_hunk:
                        current_file.hunks.append(current_hunk)

                    match = re.match(r"@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@", line)
                    if match:
                        old_start = int(match.group(1))
                        old_count = int(match.group(2)) if match.group(2) else 1
                        new_start = int(match.group(3))
                        new_count = int(match.group(4)) if match.group(4) else 1

                        current_hunk = Hunk(
                            old_start=old_start,
                            old_count=old_count,
                            new_start=new_start,
                            new_count=new_count,
                            lines=[]
                        )

            # Hunk content
            elif current_hunk is not None:
                current_hunk.lines.append(line)

        # Add the last file
        if current_file:
            if current_hunk:
                current_file.hunks.append(current_hunk)
            files.append(current_file)

        return files
