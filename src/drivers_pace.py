import fastf1
import fastf1.plotting
import seaborn as sns
import matplotlib.pyplot as plt

# 1. Enable dark theme and official F1 color mappings
fastf1.plotting.setup_mpl(mpl_timedelta_support=False, misc_mpl_mods=False, color_scheme='fastf1')

# 2. Load the 2023 Azerbaijan Grand Prix Race session
session = fastf1.get_session(2023, 'Azerbaijan', 'R')
session.load()

# 3. Filter for the top 10 finishers and remove slow outlier laps (pit stops, safety cars)
point_finishers = session.drivers[:10]
driver_laps = session.laps.pick_drivers(point_finishers).pick_quicklaps()
driver_laps = driver_laps.reset_index()

# 4. Get 3-letter driver abbreviations in finishing order and convert LapTime to seconds
finishing_order = [session.get_driver(i)["Abbreviation"] for i in point_finishers]
driver_laps["LapTime(s)"] = driver_laps["LapTime"].dt.total_seconds()

# 5. Create the plot
fig, ax = plt.subplots(figsize=(12, 6))

# Layer 1: Violin plot for overall lap time distribution (colored by Team)
sns.violinplot(
    data=driver_laps,
    x="Driver",
    y="LapTime(s)",
    hue="Driver",
    inner=None,
    density_norm="area",
    order=finishing_order,
    palette=fastf1.plotting.get_driver_color_mapping(session=session),
    legend=False,
    ax=ax
)

# Layer 2: Swarm plot for individual laps (colored by Tyre Compound)
sns.swarmplot(
    data=driver_laps,
    x="Driver",
    y="LapTime(s)",
    order=finishing_order,
    hue="Compound",
    palette=fastf1.plotting.get_compound_mapping(session=session),
    hue_order=["SOFT", "MEDIUM", "HARD"],
    linewidth=0,
    size=4,
    ax=ax
)

# 6. Formatting and labels
ax.set_xlabel("Driver")
ax.set_ylabel("Lap Time (s)")
plt.suptitle("2023 Azerbaijan Grand Prix Lap Time Distributions")
sns.despine(left=True, bottom=True)

plt.tight_layout()
plt.show()
