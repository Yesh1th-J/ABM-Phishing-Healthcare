import mesa

class StaffAgent(mesa.Agent):
    def __init__(self, model, susceptibility):
        super().__init__(model)
        self.susceptibility = susceptibility
        self.clicked = False

    def receive_phishing(self):
        if self.model.random.random() < self.susceptibility:
            self.clicked = True
        else:
            self.clicked = False

class PhishingModel(mesa.Model):
    def __init__(self, num_staff, training):
        super().__init__()

        baseline = 0.10

        if training == "annual":
            susceptibility = baseline
        elif training == "embedded":
            susceptibility = baseline * (1 - 0.095)
        elif training == "interactive":
            susceptibility = baseline * (1 - 0.19)
        elif training == "static":
            susceptibility = baseline * (1 + 0.185)

        for i in range(num_staff):
            StaffAgent(self, susceptibility)

    def run_campaign(self, filter_on):
        catch_rate = 0.60
        for agent in self.agents:
            if filter_on and self.random.random() < catch_rate:
                agent.clicked = False
            else:
                agent.receive_phishing()

# Experiment: training strategy vs filter on/off
for filter_on in [False, True]:
    if filter_on:
        print("--- Filter ON (catches 60 percent of phishing) ---")
    else:
        print("--- Filter OFF (no detection) ---")

    for training in ["annual", "embedded", "interactive", "static"]:
        total_rate = 0

        for run in range(50):
            model = PhishingModel(1000, training)
            model.run_campaign(filter_on)

            clicks = 0
            for agent in model.agents:
                if agent.clicked:
                    clicks = clicks + 1

            total_rate = total_rate + (clicks / len(model.agents))

        average_rate = total_rate / 50
        print(training, "average click rate:", round(average_rate, 4))

    print("")