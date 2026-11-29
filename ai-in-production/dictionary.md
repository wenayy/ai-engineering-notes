# 📖 Production dictionary: English root → picture → meaning

> Read one row, close your eyes, see the picture, say the meaning aloud. The roots are real etymology; the pictures and hooks are my memory aids.

## Cloud & deployment
| Word | Root | Picture 🖼️ | Meaning in the course |
|---|---|---|---|
| **Deploy** | French *déployer* "unfold" (troops) | soldiers unfolding into position | put code on servers for users |
| **Production** | Latin *producere* "lead forward" | the product leaving the factory | the live system real users touch |
| **Serverless** | server + *less* | a restaurant where you never see the kitchen | you don't manage machines (Lambda, Cloud Run) |
| **Container** | Latin *continere* "hold together" | a lunch box | code + runtime + libraries in one image |
| **Image** | Latin *imago* "copy, likeness" | a photo you can print many times | the frozen template a container starts from |
| **Registry** | Latin *registrum* "list" | a library shelf of lunch boxes | ECR / ACR / Artifact Registry |
| **Latency** | Latin *latere* "lie hidden" | the hidden wait | time until the answer arrives |
| **Concurrency** | Latin *con-currere* "run together" | runners side by side | copies running at the same time |
| **Throttle** | old English "throat" → squeeze the throat | a hand narrowing a pipe | limit requests per second |
| **Cold start** | engine on a winter morning | slow first start | first call after idle is slow |
| **Edge** (CloudFront) | the border | small shops at the town's edge | servers near users |
| **Origin** | Latin *origo* "beginning" | the spring of a river | where CloudFront fetches content |
| **Invalidate** | in- "not" + valid | stamping "EXPIRED" on old copies | clear CloudFront's cache (`/*`) |
| **Region** | Latin *regio* "area" | a country on the map | `us-east-1`, `us-west-2` |

## Security & identity
| Word | Root | Picture | Meaning |
|---|---|---|---|
| **Authentication** | Greek *authentikos* "genuine" | checking a passport | proving *who* you are (Clerk sign-in) |
| **Authorization** | Latin *auctor* "one with authority" | a stamp allowing entry | what you may *do* (IAM policy, plan) |
| **Token** | old English *tācen* "sign" | a cinema ticket | proof you carry (JWT) |
| **Federation** | Latin *foedus* "treaty" | two countries trusting each other's passports | OIDC: AWS trusts GitHub's tokens |
| **Principal** | Latin *princeps* "first" | the main actor on stage | who makes the request |
| **Assume** (a role) | Latin *assumere* "take up" | putting on a hat | get a role's temporary credentials |
| **Least privilege** | smallest + private law | a tiny key ring | only the permissions needed |
| **Secret** | Latin *secretus* "set apart" | a locked drawer | passwords in Secrets Manager |
| **Credential** | Latin *credere* "believe" | a letter that makes people believe you | keys/tokens that prove identity |
| **Propagation** | Latin *propagare* "spread (plants)" | a rumour spreading through a village | IAM changes take seconds to reach everywhere |

## Infrastructure as Code
| Word | Root | Picture | Meaning |
|---|---|---|---|
| **Terraform** | *terra* earth + *forma* shape | shaping a planet | IaC tool |
| **Declarative** | Latin *declarare* "make clear" | ordering "a tea, please" (not the steps) | describe the result, not the steps |
| **Provision** | Latin *providere* "foresee" | stocking a ship before a voyage | create infrastructure |
| **State** | Latin *status* "condition" | a map of what's built | `terraform.tfstate` |
| **Drift** | old Norse *drift* "snowdrift / pushed" | a boat drifting off course | reality ≠ code |
| **Idempotent** | Latin *idem* "same" + *potent* "powerful" | pressing a lift button twice — still one lift | running `apply` again changes nothing if nothing changed *(general term)* |
| **Taint** | Latin *tingere* "to dye" → stain | a stained shirt to rewash | force rebuild of a resource |
| **Pipeline** | pipe + line | an assembly line | CI/CD steps |

## Data & AI
| Word | Root | Picture | Meaning |
|---|---|---|---|
| **Embedding** | *embed* = put firmly inside | a fly in amber | meaning stored inside numbers (384) |
| **Vector** | Latin *vector* "carrier" | an arrow carrying meaning | list of numbers |
| **Ingest** | Latin *ingerere* "carry in" | swallowing food | load documents into the knowledge base |
| **Orchestrate** | Greek *orkhestra* (dancing place) | a conductor with a baton | Planner coordinates agents |
| **Queue** | French *queue* "tail" | a line of people (a tail) | SQS |
| **Visibility timeout** | "can be seen" + time-out | a letter hidden in your pocket | message hidden while processed |
| **Dead letter** | post office term | the undeliverable-mail box | DLQ |
| **Serverless v2 / ACU** | capacity unit | a dial for database brain size | Aurora sizing |
| **Monte Carlo** | the casino | rolling dice 500 times | random simulations |
| **Guardrail** | guard + rail | road barrier | validation around AI |
| **Observability** | Latin *observare* "watch over" | a glass-walled kitchen | traces, logs, metrics |
| **Drift** (model) | as above | a compass slowly going wrong | model gets worse as data changes |
| **Hallucination** | Latin *alucinari* "wander in mind" | a mirage | confident but false output |

## 🧠 How to use this page (routine)
1. Read **5 words** a day: say the root, the picture, the meaning.
2. Next day, cover the right two columns and recall from the word alone.
3. Any word you miss goes on a sticky note on your screen until you get it twice.
