from collections import Counter
from datetime import date

import numpy as np
import pandas as pd

from analysis.models import AnalysisStatus, MoodAnalysis

DAY_ORDER = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def compute_stats_summary(user, period_start: date, period_end: date, top_n_themes: int = 10) -> dict:
    analyses = (
        MoodAnalysis.objects.filter(
            entry__user=user,
            status=AnalysisStatus.DONE,
            entry__entry_date__gte=period_start,
            entry__entry_date__lte=period_end,
        )
        .select_related("entry")
        .order_by("entry__entry_date")
    )

    rows = [
        {"entry_date": a.entry.entry_date, "mood_score": a.mood_score, "themes": a.themes or []}
        for a in analyses
    ]

    if not rows:
        return {
            "day_of_week_mood": {},
            "top_themes": [],
            "trend": {"slope": None, "rolling_mean": []},
        }

    df = pd.DataFrame(rows)
    df["entry_date"] = pd.to_datetime(df["entry_date"])

    # Recurring themes are counted per entry, not per day. A theme mentioned in
    # 3 entries (even on the same day) carries 3x the weight of one mentioned once.
    theme_counter = Counter(theme for themes in df["themes"] for theme in themes)
    top_themes = [
        {"theme": theme, "count": count}
        for theme, count in theme_counter.most_common(top_n_themes)
    ]

    # A day's mood score is the mean of all its entries. Everything derived below
    # (day-of-week average, trend, rolling mean) operates on this one-point-per-day
    # series so a day with many entries doesn't outweigh a day with one.
    daily = df.groupby("entry_date")["mood_score"].mean().sort_index()

    day_of_week_mood = (
        daily.reset_index()
        .assign(day_of_week=lambda d: d["entry_date"].dt.day_name())
        .groupby("day_of_week")["mood_score"]
        .mean()
        .reindex(DAY_ORDER)
        .dropna()
        .round(3)
        .to_dict()
    )

    slope = None
    if len(daily) >= 2:
        x = np.arange(len(daily))
        slope = float(np.polyfit(x, daily.values, 1)[0])
    rolling_mean = daily.rolling(window=3, min_periods=1).mean().round(3).tolist()

    return {
        "day_of_week_mood": day_of_week_mood,
        "top_themes": top_themes,
        "trend": {"slope": slope, "rolling_mean": rolling_mean},
    }
