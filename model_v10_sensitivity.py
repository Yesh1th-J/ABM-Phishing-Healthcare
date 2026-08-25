import mesa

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
    def __init__(self, num_staff, baseline=0.10, train_effect=0.19,
                 retention=0.92, filter_on=True, catch_rate=0.60):
        super().__init__()
        self.week = 0
        self.baseline = baseline
        self.train_effect = train_effect
        self.retention = retention
        self.filter_on = filter_on
        self.catch_rate = catch_rate
        self.retrain_interval = 26

        for i in range(num_staff):
            StaffAgent(self, baseline)

        for agent in self.agents:
            agent.train(self.train_effect)

    def run_week(self):
        self.week = self.week + 1

        if self.week % self.retrain_interval == 0:
            for agent in self.agents:
                agent.train(self.train_effect)

        for agent in self.agents:
            if self.filter_on and self.random.random() < self.catch_rate:
                agent.clicked = False
            else:
                agent.receive_phishing()

        clicks = 0
        for agent in self.agents:
            if agent.clicked:
                clicks = clicks + 1

        for agent in self.agents:
            agent.forget(self.retention)

        return clicks / len(self.agents)


def run_model(baseline, train_effect, retention, catch_rate, runs=50, weeks=56, num_staff=1000):
    total = 0
    for r in range(runs):
        model = PhishingModel(num_staff, baseline=baseline, train_effect=train_effect,
                              retention=retention, filter_on=True, catch_rate=catch_rate)
        weekly = []
        for w in range(weeks):
            weekly.append(model.run_week())
        total = total + (sum(weekly) / weeks)
    return total / runs

from SALib.sample import sobol as sobol_sample
from SALib.analyze import sobol as sobol_analyze
import numpy as np

problem = {
    "num_vars": 4,
    "names": ["baseline", "train_effect", "retention", "catch_rate"],
    "bounds": [
        [0.08, 0.17],
        [0.10, 0.19],
        [0.85, 0.95],
        [0.40, 0.80]
    ]
}

param_values = sobol_sample.sample(problem, 64)
print("Number of model runs needed:", len(param_values))

Y = np.zeros(len(param_values))

for i in range(len(param_values)):
    baseline, train_effect, retention, catch_rate = param_values[i]
    Y[i] = run_model(baseline, train_effect, retention, catch_rate)
    if i % 50 == 0:
        print("  completed", i, "of", len(param_values))

print("All runs complete.")

Si = sobol_analyze.analyze(problem, Y)

print("")
print("First-order sensitivity (effect of each parameter alone):")
for name, val in zip(problem["names"], Si["S1"]):
    print(" ", name, ":", round(val, 4))

print("")
print("Total sensitivity (including interactions):")
for name, val in zip(problem["names"], Si["ST"]):
    print(" ", name, ":", round(val, 4))