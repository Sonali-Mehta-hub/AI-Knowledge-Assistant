# AI-Knowledge-Assistant

## Retrieval relevance threshold

The backend filters retrieved chunks using `RAG_MIN_SIMILARITY` (default
`0.60`) before generation. Set it in `backend/.env`; valid values are from
`0.0` to `1.0`. Chroma's cosine distance is converted to similarity as
`1 - distance`. Greetings are handled before retrieval and do not depend on
this threshold.

The default was checked against the current local collection with the
`BAAI/bge-small-en-v1.5` query embedder. Observed top-result similarities:

| Query | Similarity |
| --- | ---: |
| `Hiii` | 0.4971 |
| `Good morning` | 0.5873 |
| `What is the password policy?` | 0.6540 |
| `Who coordinates employee onboarding?` | 0.8093 |
| `What responsibilities does HR have when a new hire joins?` | 0.7672 |
| `What is Google's revenue?` | 0.5522 |
| `What is the moon made of?` | 0.4684 |

At `0.60`, these greeting, unrelated, and unsupported-query matches are
filtered while the tested security and onboarding matches remain eligible.
This is an initial cutoff for the current corpus, not a universal score
calibration. Re-evaluate it when the embedding model or indexed knowledge
changes. Eligible chunks are still not automatically cited: the answer's
evidence IDs are checked against the retrieved chunk IDs, and only validated
evidence records become API citations and sources.
