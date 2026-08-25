import mesa

class StaffAgent(mesa.Agent):
    def __init__(self, model, untrained_susceptibility):
        super().__init__(model)
        self.untrained = untrained_susceptibility
        self.susceptibility = untrained_susceptibility
        self.clicked = False

    def train(self, effect):
        trained_level = self.untrained * (1 - effect)
        self.susceptibility = trained_level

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
    def __init__(self, num_staff, population, filter_on=False, catch_rate=0.60, baseline=0.10):
        super().__init__()
        self.population = population
        self.week = 0
        self.filter_on = filter_on
        self.catch_rate = catch_rate
        self.baseline = baseline

        for i in range(num_staff):
            StaffAgent(self, self.baseline)

        if population == "trained_once" or population == "trained_repeatedly":
            for agent in self.agents:
                agent.train(0.19)

    def run_week(self):
        self.week = self.week + 1

        if self.population == "trained_repeatedly" and self.week % 12 == 0:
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

runs = 30

print("Population: trained_repeatedly, baseline 0.10")
print("")

print("No filter:")
yearly_averages = []
for run in range(runs):
    model = PhishingModel(1000, "trained_repeatedly")
    weekly_rates = []
    for week in range(52):
        weekly_rates.append(model.run_week())
    yearly_averages.append(sum(weekly_rates) / 52)
no_filter_mean = sum(yearly_averages) / runs
print("  yearly mean click rate:", round(no_filter_mean, 4))
print("")

print("With filter at different catch-rates:")
for catch in [0.10, 0.20, 0.30, 0.40, 0.50, 0.60, 0.70, 0.80, 0.90]:
    yearly_averages = []
    for run in range(runs):
        model = PhishingModel(1000, "trained_repeatedly", filter_on=True, catch_rate=catch)
        weekly_rates = []
        for week in range(52):
            weekly_rates.append(model.run_week())
        yearly_averages.append(sum(weekly_rates) / 52)
    mean = sum(yearly_averages) / runs
    print("  catch-rate", catch, "-> yearly mean click rate:", round(mean, 4))