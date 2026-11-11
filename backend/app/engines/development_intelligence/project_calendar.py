"""
Phase 07.5 — Project Calendar & Milestone Engine.
Handles working days calculations, shift modeling, statutory Maharashtra public holidays,
monsoon productivity adjustments, and milestone tracking.
"""

from __future__ import annotations

import datetime
import logging
from typing import Any, Dict, List, Optional, Set, Tuple, Union

from .schemas import MilestoneRecord, ProjectCalendarConfig

logger = logging.getLogger(__name__)

# Standard statutory public holidays for Maharashtra / PMRDA jurisdiction (2026-2027 sample set)
PUNE_STATUTORY_HOLIDAYS_2026: Set[str] = {
    "2026-01-26",  # Republic Day
    "2026-03-04",  # Holi (Dhulivandan)
    "2026-03-20",  # Gudi Padwa (Maharashtra New Year)
    "2026-04-14",  # Dr. Babasaheb Ambedkar Jayanti
    "2026-05-01",  # Maharashtra Day / Labour Day
    "2026-08-15",  # Independence Day
    "2026-09-14",  # Ganesh Chaturthi
    "2026-10-02",  # Mahatma Gandhi Jayanti
    "2026-10-20",  # Dussehra (Vijayadashami)
    "2026-11-09",  # Diwali (Laxmi Pujan)
    "2026-12-25",  # Christmas
    # 2027 forward buffer
    "2027-01-26",
    "2027-05-01",
    "2027-08-15",
    "2027-10-02",
}


class ProjectCalendarEngine:
    """
    Computes accurate calendar dates from working day durations.
    Respects weekly rest days, gazetted holidays, and seasonal monsoon dampening.
    """

    def __init__(self, config: Optional[ProjectCalendarConfig] = None) -> None:
        self.config = config or ProjectCalendarConfig()
        self.holidays: Set[str] = set(self.config.holidays) if self.config.holidays else PUNE_STATUTORY_HOLIDAYS_2026

    def is_working_day(self, date: Union[datetime.date, str]) -> bool:
        """
        Check if a given date is an active construction working day.
        """
        if isinstance(date, str):
            date = datetime.date.fromisoformat(date)

        # Python weekday(): Monday is 0, Sunday is 6
        weekday = date.weekday()

        # 5-day week: Mon-Fri working (Sat=5, Sun=6 non-working)
        # 6-day week: Mon-Sat working (Sun=6 non-working)
        # 7-day week: Mon-Sun working
        if self.config.working_days_per_week == 5 and weekday in (5, 6):
            return False
        if self.config.working_days_per_week == 6 and weekday == 6:
            return False

        # Check gazetted holidays
        iso_str = date.isoformat()
        if iso_str in self.holidays:
            return False

        # Check planned shutdowns
        for shutdown in self.config.planned_shutdowns:
            s_start = shutdown.get("start")
            s_end = shutdown.get("end")
            if s_start and s_end and s_start <= iso_str <= s_end:
                return False

        return True

    def get_monsoon_factor(self, date: Union[datetime.date, str]) -> float:
        """
        Returns monsoon productivity attenuation factor (0.70x in June-Sept, 1.0x otherwise).
        """
        if isinstance(date, str):
            date = datetime.date.fromisoformat(date)
        if date.month in self.config.monsoon_months:
            return self.config.monsoon_productivity_factor
        return 1.0

    def add_working_days(
        self,
        start_date: Union[datetime.date, str],
        working_days: int,
        is_outdoor_heavy: bool = False,
        apply_monsoon_buffer: bool = True,
    ) -> datetime.date:
        """
        Add a specified number of working days to start_date, skipping non-working days.
        If outdoor activity occurs during monsoon months, adjust for productivity factor.
        """
        if isinstance(start_date, str):
            start_date = datetime.date.fromisoformat(start_date)

        if working_days <= 0:
            return start_date

        current_date = start_date
        accumulated_days = 0.0
        target_days = float(working_days)

        # Increment day by day
        while accumulated_days < target_days:
            if self.is_working_day(current_date):
                # Productivity adjustment during peak Maharashtra monsoon (June to Sept)
                factor = 1.0
                if (
                    apply_monsoon_buffer
                    and is_outdoor_heavy
                    and current_date.month in self.config.monsoon_months
                ):
                    factor = self.config.monsoon_productivity_factor

                accumulated_days += factor

            if accumulated_days >= target_days:
                break

            current_date += datetime.timedelta(days=1)

        return current_date

    def calculate_working_days_between(
        self, start_date: datetime.date, end_date: datetime.date
    ) -> int:
        """
        Calculate total valid working days between two dates inclusive.
        """
        if start_date > end_date:
            return 0

        working_days = 0
        curr = start_date
        while curr <= end_date:
            if self.is_working_day(curr):
                working_days += 1
            curr += datetime.timedelta(days=1)

        return working_days

    def generate_milestone_tracking(
        self, tasks_dict: Dict[str, Any], start_date_iso: str
    ) -> List[MilestoneRecord]:
        """
        Generates formal milestone records corresponding to key construction events.
        """
        milestones_def = [
            ("M01", "Preliminary Investigation & Surveys Complete", "TSK-002-SRV"),
            ("M02", "Statutory Approvals & Environmental Clearance Sanctioned", "TSK-004-APP"),
            ("M03", "Site Mobilization & Excavation Complete", "TSK-008-EXC"),
            ("M04", "Foundation & Substructure Raft Cast", "TSK-009-FND"),
            ("M05", "RCC Superstructure Topping Out", "TSK-010-STR"),
            ("M06", "Masonry Envelope & Facade Enclosure", "TSK-011-MSN"),
            ("M07", "MEP, Fire Fighting & HVAC Primary Installation", "TSK-014-HVC"),
            ("M08", "Architectural Finishes & External Infrastructure Ready", "TSK-016-INF"),
            ("M09", "Testing, Commissioning & Final Handover", "TSK-018-HND"),
        ]

        milestone_records: List[MilestoneRecord] = []
        for mid, name, linked_tid in milestones_def:
            task = tasks_dict.get(linked_tid)
            if task:
                target_date = task.get("end_date", start_date_iso)
                is_crit = task.get("is_critical", False)
                milestone_records.append(
                    MilestoneRecord(
                        milestone_id=mid,
                        name=name,
                        target_date=target_date,
                        linked_task_id=linked_tid,
                        is_critical=is_crit,
                        status="SCHEDULED",
                        description=f"Milestone tied to task {linked_tid}",
                    )
                )
            else:
                # If specific linked task not found, use estimated offset
                milestone_records.append(
                    MilestoneRecord(
                        milestone_id=mid,
                        name=name,
                        target_date=start_date_iso,
                        linked_task_id=linked_tid,
                        is_critical=False,
                        status="PENDING_DEPENDENCY",
                        description="Tentative milestone",
                    )
                )

        return milestone_records


_default_calendar: Optional[ProjectCalendarEngine] = None


def get_project_calendar_engine(
    config: Optional[ProjectCalendarConfig] = None,
) -> ProjectCalendarEngine:
    """Retrieve or initialize ProjectCalendarEngine singleton."""
    global _default_calendar
    if _default_calendar is None or config is not None:
        _default_calendar = ProjectCalendarEngine(config)
    return _default_calendar
