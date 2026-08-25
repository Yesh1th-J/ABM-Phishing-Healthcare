import mesa
import matplotlib.pyplot as plt

class StaffAgent(mesa.Agent):
    def __init__(self, model, untrained_susceptibility, workload_group):
        super().__init__(model)
        self.untrained = untrained_susceptibility
        self.susceptibility = untrained_susceptibility
        self.workload_group = workload_group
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
    def __init__(self, num_staff, training_group, filter_on=False, catch_rate=0.60,
                 baseline=0.10, workload_spread=0.0):
        super().__init__()
        self.training_group = training_group
        self.week = 0
        self.filter_on = filter_on
        self.catch_rate = catch_rate
        self.baseline = baseline
        self.retrain_interval = 26

        num_high = int(num_staff * 0.30)
        num_medium = int(num_staff * 0.50)

        for i in range(num_staff):
            if i < num_high:
                group = "high"
                susceptibility = baseline * (1 + workload_spread)
            elif i < num_high + num_medium:
                group = "medium"
                susceptibility = baseline
            else:
                group = "low"
                susceptibility = baseline * (1 - workload_spread)

            StaffAgent(self, susceptibility, group)

        if training_group == "trained_once" or training_group == "trained_repeatedly":
            for agent in self.agents:
                agent.train(0.19)

    def run_week(self):
        self.week = self.week + 1

        if self.training_group == "trained_repeatedly" and self.week % self.retrain_interval == 0:
            for agent in self.agents:
                agent.train(0.19)

        for agent in self.agents:
            if self.filter_on and self.random.random() < self.catch_rate:
                agent.clicked = False
            else:
                agent.receive_phishing()

        counts = {"high": [0, 0], "medium": [0, 0], "low": [0, 0]}
        for agent in self.agents:
            counts[agent.workload_group][1] = counts[agent.workload_group][1] + 1
            if agent.clicked:
                counts[agent.workload_group][0] = counts[agent.workload_group][0] + 1

        for agent in self.agents:
            agent.forget(0.92)

        return counts

RUNS = 50
WEEKS = 56

for spread in [0.0, 0.2, 0.4]:
    print("=== Workload spread:", spread, "===")

    totals = {"high": [0, 0], "medium": [0, 0], "low": [0, 0]}

    for run in range(RUNS):
        model = PhishingModel(1000, "trained_repeatedly", workload_spread=spread)
        for week in range(WEEKS):
            counts = model.run_week()
            for group in totals:
                totals[group][0] = totals[group][0] + counts[group][0]
                totals[group][1] = totals[group][1] + counts[group][1]

    overall_clicks = 0
    overall_staff = 0
    for group in ["high", "medium", "low"]:
        rate = totals[group][0] / totals[group][1]
        print(" ", group, "workload click rate:", round(rate, 4))
        overall_clicks = overall_clicks + totals[group][0]
        overall_staff = overall_staff + totals[group][1]

    print("  overall:", round(overall_clicks / overall_staff, 4))
    print("")