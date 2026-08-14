import pandas as pd

sampled_chunks = []

for chunk in pd.read_csv("data/BasicCompanyDataAsOneFile-2026-08-01.csv", chunksize=200_000):
    sampled_chunks.append(chunk.sample(n=min(15, len(chunk)), random_state=42))

sample = pd.concat(sampled_chunks, ignore_index=True)
print(sample.shape)
sample.to_csv("data/sample_companies.csv", index=False)