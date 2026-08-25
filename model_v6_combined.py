import mesa
import matplotlib.pyplot as plt

class StaffAgent(mesa.Agent):
    def __init__(self, model, untrained_susceptibility):
        super().__init__(model)
        self.untrained = untrained_susceptibility
        self.susceptibility = untrained_susceptibility
        self.clicked = False

    def train(self, effect):
        self.susceptibility = self.untrained * (1 - effect)

    def forget(self, retention):
        gap = self.untrained - self.susceptibility
        gap = gap * retention
        self.susceptibility = self.untrained - gap

    def receive_phishing(self):
        if self.model.random.random() < self.susceptibility:
            self.clicked = True
        else:
            self.clicked = False

class PhishingModel(mesa.Model):
    def __init__(self, num_staff, training_group, filter_on=False, catch_rate=0.60, baseline=0.10):
        super().__init__()
        self.training_group = training_group
        self.week = 0
        self.filter_on = filter_on
        self.catch_rate = catch_rate
        self.baseline = baseline
        self.retrain_interval = 26

        for i in range(num_staff):
            StaffAgent(self, self.baseline)

        if training_group == "trained_once" or training_group == "trained_repeatedly":
            for agent in self.agents:
                agent.train(0.19)

    def run_week(self):
        self.week = self.week + 1

        if self.training_group == "trained_repeatedly" and self.week % self.retrain_interval == 0:
            for agent in self.agents:
                agent.train(0.19)

        clicks = 0
        for agent in self.agents:
            if self.filter_on and self.random.random() < self.catch_rate:
                agent.clicked = False
            else:
                agent.receive_phishing()
            if agent.clicked:
                clicks = clicks + 1

        for agent in self.agents:
            agent.forget(0.92)

        return clicks / len(self.agents)

RUNS = 50
WEEKS = 56

combinations = [
    ("No training, no filter", "never_trained", False),
    ("Training only", "trained_repeatedly", False),
    ("Filter only", "never_trained", True),
    ("Training and filter", "trained_repeatedly", True)
]

curves = {}

for label, training_group, filter_on in combinations:
    weekly_totals = [0] * WEEKS
    yearly_averages = []

    for run in range(RUNS):
        model = PhishingModel(1000, training_group, filter_on=filter_on, catch_rate=0.60)
        weekly_rates = []
        for week in range(WEEKS):
            rate = model.run_week()
            weekly_rates.append(rate)
            weekly_totals[week] = weekly_totals[week] + rate
        yearly_averages.append(sum(weekly_rates) / WEEKS)

    weekly_avg = [total / RUNS for total in weekly_totals]
    curves[label] = weekly_avg

    mean = sum(yearly_averages) / RUNS
    print(label)
    print("  mean click rate: ", round(mean, 4))
    print("  range:", round(min(yearly_averages), 4), "to", round(max(yearly_averages), 4))
    print("")

weeks = list(range(1, WEEKS + 1))

plt.figure(figsize=(12, 6))

for label, training_group, filter_on in combinations:
    plt.plot(weeks, curves[label], label=label)

plt.axvline(x=26, color="grey", linestyle=":", linewidth=1)
plt.axvline(x=52, color="grey", linestyle=":", linewidth=1)

plt.title("Weekly click rate over 13 months: training and filter combinations")
plt.xlabel("Week")
plt.ylabel("Click rate (lower is better)")
plt.legend(loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=3)
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig("combined_controls.png")
print("Chart saved as combined_controls.png")