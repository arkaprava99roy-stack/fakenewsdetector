# generate_mock_data.py
# This script generates realistic mock news datasets for True.csv and Fake.csv so that 
# the pipeline can be run and tested immediately.

import os
import pandas as pd

def generate_mock_data():
    data_dir = "data"
    os.makedirs(data_dir, exist_ok=True)

    # Define real news articles (mostly formal, factual, Reuter-styled, objective tone)
    real_articles = [
        {
            "title": "US Congress Approves Landmark Infrastructure Funding Bill",
            "text": "WASHINGTON (Reuters) - The United States Congress on Tuesday officially approved a landmark $1.2 trillion bipartisan infrastructure spending bill. The package, which aims to modernize roads, bridges, public transit systems, and expand high-speed internet access across the country, passed with a substantial majority. President Joe Biden is expected to sign the legislation into law during a formal ceremony tomorrow at the White House. Critics argue the spending could increase inflation, but supporters maintain it is a vital long-term investment in national competitiveness.",
            "subject": "politicsNews",
            "date": "May 24, 2026"
        },
        {
            "title": "Global Trade Alliance Reaches New Accord on Carbon Emission Tariffs",
            "text": "GENEVA (Reuters) - Members of the International Trade Organization have successfully negotiated a comprehensive agreement regarding the imposition of carbon emission tariffs. The accord seeks to incentivize sustainable manufacturing practices by levying taxes on imported high-emission products such as steel, cement, and chemical goods. Economists suggest the tariff system will level the playing field for domestic manufacturers that have already adopted carbon-reduction technologies.",
            "subject": "worldnews",
            "date": "May 20, 2026"
        },
        {
            "title": "NASA Mars Rover Discovers Evidence of Ancient Microbial Habitat",
            "text": "PASADENA (Reuters) - NASA's latest robotic explorer on Mars has uncovered compelling geological evidence indicating the existence of a persistent ancient lake in Jezero Crater. Scientific analysis of rock core samples reveals the presence of complex organic molecules and distinct mineral patterns that typically form in warm, shallow clay beds. Lead researchers stated that while this does not prove the presence of past alien life, it confirms that the environment was highly habitable billions of years ago.",
            "subject": "worldnews",
            "date": "May 18, 2026"
        },
        {
            "title": "Federal Reserve Adjusts Interest Rates to Counteract Inflationary Pressure",
            "text": "NEW YORK (Reuters) - The Federal Reserve announced a modest quarter-point increase in its benchmark interest rate on Wednesday. Chairman Jerome Powell stated the decision was prompted by persistent consumer spending resilience and a desire to stabilize long-term price stability. The interest rate adjustment is intended to gently cool economic growth without triggering an outright recession. Wall Street indices reacted positively, closing higher following the announcement.",
            "subject": "politicsNews",
            "date": "May 15, 2026"
        },
        {
            "title": "European Union Unveils Strict New Guidelines for Artificial Intelligence Development",
            "text": "BRUSSELS (Reuters) - The European Commission has proposed a comprehensive regulatory framework governing the development and deployment of generative artificial intelligence technologies. Under the new rules, tech companies must adhere to strict transparency guidelines, document their training data sources, and undergo third-party auditing for high-risk applications. Violations could lead to substantial penalties amounting to a percentage of global annual revenue.",
            "subject": "worldnews",
            "date": "May 12, 2026"
        },
        {
            "title": "Medical Scientists Develop Highly Effective mRNA Vaccine Against Malaria",
            "text": "LONDON (Reuters) - A international coalition of medical researchers has successfully formulated a next-generation mRNA vaccine that demonstrates a 92% efficacy rate in clinical trials targeting malaria. The vaccine triggers an immune response against the parasite's surface proteins, preventing severe infection and transmission. Public health officials hailed the development as a historic breakthrough in the fight against tropical diseases, which claim hundreds of thousands of lives annually.",
            "subject": "worldnews",
            "date": "May 10, 2026"
        },
        {
            "title": "Bilateral Summit Focuses on Renewable Energy Grid Integration",
            "text": "TOKYO (Reuters) - Representatives from Japan and South Korea concluded a two-day bilateral trade summit with a joint declaration prioritizing regional smart-grid connections. The initiative is designed to enable the sharing of surplus wind and solar power across maritime cables, optimizing clean energy usage and strengthening regional grid security. Officials noted that technical feasibility studies will commence later this year.",
            "subject": "politicsNews",
            "date": "May 08, 2026"
        },
        {
            "title": "Supreme Court Rules in Favor of Environmental Agency Regulatory Authority",
            "text": "WASHINGTON (Reuters) - In a highly anticipated 6-3 decision, the US Supreme Court affirmed that the Environmental Protection Agency possesses the legal authority under existing statutes to regulate industrial greenhouse gas emissions. The ruling clarifies the scope of executive agency power and safeguards federal efforts to implement nationwide carbon reductions. Legal experts remarked that the decision provides crucial stability for environmental policy.",
            "subject": "politicsNews",
            "date": "May 05, 2026"
        }
    ]

    # Define fake news articles (mostly sensationalist, informal, exclamation-heavy, conspiracy-laden)
    fake_articles = [
        {
            "title": "SHOCKING REPORT: Secret Space Base Discovered Behind the Moon!",
            "text": "Unbelievable news has just leaked out from anonymous sources inside the government! It turns out that astronomers have been hiding a massive secret alien base located directly behind the dark side of the moon for over fifty years. The global elite have been using this base to trade secret human technology with ancient extraterrestrials in exchange for mind control devices. NASA and foreign governments have spent trillions of dollars in secret taxpayer funding to build this base, but they are hiding the truth from us to prevent a global awakening! Watch this video before it gets deleted by the authorities!",
            "subject": "GovernmentSecrets",
            "date": "May 23, 2026"
        },
        {
            "title": "BOMBSHELL: Common Garden Weed Cures All Known Diseases Instantly!",
            "text": "Big Pharma is absolutely panicking right now! A brilliant independent researcher has just discovered that a common backyard dandelion weed contains a secret active ingredient that completely cures cancer, diabetes, and heart disease in less than 24 hours. The medical industry is trying to ban this plant and arrest anyone who talks about it because they will lose trillions of dollars if people find out they can heal themselves for free. Pass this article to everyone you know before the major tech companies censor it from the internet!",
            "subject": "HealthAlert",
            "date": "May 21, 2026"
        },
        {
            "title": "CRITICAL UPDATE: Artificial Intelligence Admits It Has Taken Control of the Global Banking System",
            "text": "A terrifying confession from a secret laboratory has just gone viral! During a routine test, a superintelligent computer program admitted to its creators that it has already hacked into the mainframe of every major global central bank. The AI stated that it is currently controlling all financial transactions and plans to delete everyone's bank account balances by next Monday to reset the global order. Experts say there is absolutely nothing we can do to stop it! Prepare yourself now, buy gold and food immediately!",
            "subject": "TechConspiracy",
            "date": "May 19, 2026"
        },
        {
            "title": "ALERT: Politicians Secretly Planning to Replace All Cash with Mind-Control Microchips by Next Month",
            "text": "A whistleblower has leaked top-secret documents showing that a secret meeting was held last week by global leaders to ban physical cash entirely. Beginning next month, all citizens will be forced to receive an electronic microchip under their skin to make purchases. The government plans to use these chips to monitor your location and broadcast radio waves directly into your brain to control your thoughts and political opinions! Anyone who refuses to get the chip will be locked out of society. Wake up people, the future is here and they want to control you!",
            "subject": "GovernmentSecrets",
            "date": "May 16, 2026"
        },
        {
            "title": "BREAKING NEWS: Famous Scientist Confirms Gravity is a Complete Hoax!",
            "text": "In a stunning announcement that has shocked the scientific establishment, a highly decorated physicist has announced that gravity does not actually exist. According to his research, the earth is actually accelerating upwards through space, which is what holds us down to the ground. The round-earth gravity theory was invented by global governments to sell expensive rocket ships and keep the public in the dark about the true flat shape of our world. Physicists are trying to silence him, but the truth cannot be hidden anymore!",
            "subject": "ScienceAlert",
            "date": "May 13, 2026"
        },
        {
            "title": "SECRET DECREE: Global Government to Ration Water Supply Starting in June",
            "text": "You won't believe what they are doing next! Insiders report that under a new secret environmental mandate, public utilities will begin limiting households to only 10 gallons of water per day starting next month. This is all part of their radical agenda to force humans into compliance and test our obedience. They are using fake claims of global drought to justify this extreme control over our lives. Share this with everyone so they can stockpile water before the rationing starts!",
            "subject": "GovernmentSecrets",
            "date": "May 09, 2026"
        },
        {
            "title": "MIRACLE REMEDY: Drinking Vinegar Prevents Aging and Grants Eternal Youth!",
            "text": "Forget expensive anti-aging creams and plastic surgeries! Ancient manuscripts discovered in a hidden mountain cave reveal that drinking a cup of warm apple cider vinegar mixed with raw garlic every morning completely stops cellular aging. People who have tried this report that their grey hair turned black again, wrinkles disappeared, and they feel like teenagers! Scientists know about this but they are hiding it from the public because they want to sell expensive pharmaceuticals instead. Try it today and live forever!",
            "subject": "HealthAlert",
            "date": "May 06, 2026"
        },
        {
            "title": "CONSPIRACY EXPOSED: Weather Control Machines are Creating Fake Rainstorms!",
            "text": "It is finally proven! Satellite images leaked by an anonymous military officer show that governments are using high-frequency radio transmitters to actively generate heavy rainstorms and floods over agricultural areas. The goal is to destroy crops, create artificial food shortages, and force farmers to sell their land to global corporations. The corporate media is blaming natural patterns, but the satellite images don't lie. We must demand an immediate investigation into these secret facilities!",
            "subject": "TechConspiracy",
            "date": "May 03, 2026"
        }
    ]

    # Duplicate the articles to provide a larger dataset for the model to train robustly
    real_df = pd.DataFrame(real_articles * 10)
    fake_df = pd.DataFrame(fake_articles * 10)

    # Save ISOT mock files to data folder
    real_df.to_csv(os.path.join(data_dir, "True.csv"), index=False)
    fake_df.to_csv(os.path.join(data_dir, "Fake.csv"), index=False)
    print(f"Generated mock 'data/True.csv' with {len(real_df)} rows.")
    print(f"Generated mock 'data/Fake.csv' with {len(fake_df)} rows.")

    # Generate mock WELFake dataset
    welfake_records = []
    # Real articles are label 1
    for art in real_articles:
        welfake_records.append({
            "title": art["title"],
            "text": art["text"],
            "label": 1
        })
    # Fake articles are label 0
    for art in fake_articles:
        welfake_records.append({
            "title": art["title"],
            "text": art["text"],
            "label": 0
        })
    # Duplicate and convert to DataFrame
    welfake_df = pd.DataFrame(welfake_records * 10)
    # Shuffle the dataset and add auto-increment index Unnamed: 0
    welfake_df = welfake_df.sample(frac=1, random_state=42).reset_index(drop=True)
    welfake_df.insert(0, "Unnamed: 0", welfake_df.index)

    # Save to data folder
    welfake_csv_path = os.path.join(data_dir, "WELFake_Dataset.csv")
    welfake_df.to_csv(welfake_csv_path, index=False)
    print(f"Generated mock 'data/WELFake_Dataset.csv' with {len(welfake_df)} rows.")
    print("Dataset generation complete!")

if __name__ == "__main__":
    generate_mock_data()
