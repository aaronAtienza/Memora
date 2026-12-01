"""Team details shown on the About page.

EDIT THIS FILE: replace the placeholders with your real names and roles.
Delete the last member if your group has four people.
"""

from dataclasses import dataclass
from typing import Tuple


@dataclass(frozen=True)
class TeamMember:
    name: str
    role: str


SCHOOL = "Batangas State University"
COURSE = "Bachelor of Science in Information Technology"
PROJECT_TITLE = "Page Replacement (FIFO, LRU, Optimal)"

TEAM_MEMBERS: Tuple[TeamMember, ...] = (
    TeamMember("Apellido, Brent June Patrick", "Quality Assurance and Quality Control"),
    TeamMember("Atienza, Jann Aaron", "Project Manager/Fullstack Developer"),
    TeamMember("Dimaunahan, Jian Carlo", "Documentation and Frontend Developer"),
    TeamMember("Manalo, Chriz Ivan", "Documentation and Frontend Developer"),
)
