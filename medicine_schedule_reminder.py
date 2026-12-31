"""MedLab Medicine Schedule Reminder - educational demo, not medical advice."""
from dataclasses import dataclass, field
from datetime import time, timedelta, datetime

FREQUENCY_TIMES = {
    "once_daily": [time(8, 0)],
    "twice_daily": [time(8, 0), time(20, 0)],
    "three_times_daily": [time(8, 0), time(14, 0), time(20, 0)],
    "four_times_daily": [time(6, 0), time(12, 0), time(18, 0), time(22, 0)],
    "at_bedtime": [time(22, 0)],
}


@dataclass
class Medicine:
    name: str
    dose: str
    frequency: str
    with_food: bool = False

    def times(self) -> list[time]:
        if self.frequency not in FREQUENCY_TIMES:
            raise ValueError(f"unknown frequency: {self.frequency}")
        return FREQUENCY_TIMES[self.frequency]


@dataclass
class Schedule:
    medicines: list[Medicine] = field(default_factory=list)
    taken: set[tuple[str, str]] = field(default_factory=set)

    def daily_plan(self) -> list[dict]:
        plan = []
        for med in self.medicines:
            for t in med.times():
                plan.append({"time": t.strftime("%H:%M"), "medicine": med.name,
                             "dose": med.dose, "with_food": med.with_food,
                             "taken": (med.name, t.strftime("%H:%M")) in self.taken})
        return sorted(plan, key=lambda x: x["time"])

    def mark_taken(self, medicine: str, time_label: str) -> None:
        self.taken.add((medicine, time_label))

    def adherence_pct(self) -> float:
        plan = self.daily_plan()
        if not plan:
            return 100.0
        done = sum(1 for item in plan if item["taken"])
        return round(done / len(plan) * 100, 1)

    def next_dose(self, now: time) -> dict | None:
        for item in self.daily_plan():
            dose_time = time.fromisoformat(item["time"])
            if dose_time > now and not item["taken"]:
                return item
        return None


def refill_days(tablets_left: int, doses_per_day: int) -> int:
    if doses_per_day <= 0:
        raise ValueError("doses_per_day must be positive")
    return tablets_left // doses_per_day


def demo() -> None:
    schedule = Schedule([
        Medicine("Demo Vitamin D", "1 tablet", "once_daily", with_food=True),
        Medicine("Demo Sample A", "500 mg", "twice_daily"),
        Medicine("Demo Sample B", "10 mg", "at_bedtime"),
    ])
    schedule.mark_taken("Demo Vitamin D", "08:00")
    schedule.mark_taken("Demo Sample A", "08:00")
    print("MedLab Medicine Schedule (educational demo only)")
    for item in schedule.daily_plan():
        mark = "done" if item["taken"] else "pending"
        food = " with food" if item["with_food"] else ""
        print(f"  {item['time']} {item['medicine']} {item['dose']}{food} [{mark}]")
    print("Adherence so far:", schedule.adherence_pct(), "%")
    print("Next dose after 09:00:", schedule.next_dose(time(9, 0)))
    print("Refill: 28 tablets at 2/day lasts", refill_days(28, 2), "days")


if __name__ == "__main__":
    demo()
