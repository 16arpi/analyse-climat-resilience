import pandas as pd

def filter(string):
    if "article" in string.lower():
        return False
    return True

df = pd.read_csv("corpus.csv")
df = df[df["sujet"].apply(filter)]

df.to_csv("./corpus_f.csv", index=None)
