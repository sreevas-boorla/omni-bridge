# Omni-Bridge AI — Presentation Speaker Script

Use this alongside the PPT. Each section = 1 slide. Total time: ~10-12 minutes.

---

## Slide 1: Title (30 seconds)

> "Good [morning/afternoon]. We are Team Omni-Bridge, and we're here to present our solution for Theme 2 — Two-Way Interoperability between Single Window Systems and Legacy Department Systems.
>
> Our project is called **Omni-Bridge AI** — an intelligent, agentic middleware that uses AI to translate data between modern and legacy government systems, without touching either system's code."

---

## Slide 2: The Problem (1.5 minutes)

> "Let's talk about the real problem. India's government runs on thousands of legacy systems — some built 15-20 years ago. The new Single Window Systems being deployed speak a completely different data language.
>
> Look at this example from Karnataka's Revenue Department. The legacy system stores an applicant's name as `ApplicantName`, dates as `DD/MM/YYYY`, and the father's name as `FatherName`. The modern SWS uses `citizen_full_name`, ISO 8601 dates, and `parent_guardian_name`.
>
> Same data, completely different schemas. And here's the pain: static mapping tables break every time a schema changes. Manual integration takes **6 to 18 months per department**. Citizens are the ones who suffer — waiting months for services that should take days."

---

## Slide 3: Our Solution (1.5 minutes)

> "Our solution is an **AI-powered middleware layer** that sits between the legacy system and the SWS. It doesn't modify either system — it acts as a semantic translator.
>
> What makes this different from a static mapping table? Three things:
>
> **First**, semantic mapping — our AI agent understands that `DOB` and `date_of_birth` refer to the same concept, even though the strings are completely different.
>
> **Second**, confidence scoring — every field mapping gets a 0-100% confidence score. The system doesn't blindly trust its own output.
>
> **Third**, human-in-the-loop — if any mapping falls below 85% confidence, it's sent to an admin for review. This is critical for government data — you can't afford incorrect records."

---

## Slide 4: Technical Architecture (1 minute)

> "Here's our architecture. Three services, all containerized with Docker.
>
> On the left, we have **mock legacy APIs** built with Express, simulating a Karnataka Revenue Department system. On the right, **mock SWS endpoints**.
>
> In the center is our **AI backend** — a FastAPI server running a LangGraph agent. The agent uses a 4-node pipeline: it ingests both schemas, scores similarity for every possible field pairing, generates optimal mappings using a greedy assignment algorithm, and then checks overall confidence to decide if human review is needed.
>
> The React dashboard gives administrators real-time visibility into translations, validations, and conflicts."

---

## Slide 5: Semantic Translation (1.5 minutes)

> "Let me show you actual results from our running system.
>
> We fed in the legacy schema with 10 fields and the SWS schema with 10 fields. The agent correctly mapped all 10 — look at this table.
>
> `DOB` to `date_of_birth` — 100% confidence. The system expanded the abbreviation 'DOB' to 'date of birth' and matched it perfectly.
>
> `TalukaName` to `taluk_name` — 100%. Simple case normalization.
>
> `Address` to `residential_address` — 91%. It recognized that one contains the other.
>
> Now look at the interesting ones — `FatherName` to `parent_guardian_name` at 61%, and `ApplicantName` to `citizen_full_name` at 56%. These are semantically related but the strings are very different. With fuzzy matching alone, the system correctly flags these for human review. But when we enable the Groq LLM, these jump to 90%+ because the AI understands the semantic relationship."

---

## Slide 6: Human-in-the-Loop (1 minute)

> "This is our safety net. Government data must be accurate — we can't auto-apply uncertain mappings.
>
> The flow is simple: the AI maps fields, scores them, and anything below 85% goes to a Validation Queue. An admin sees the flagged mappings in our dashboard with three options: approve it as-is, edit the target field manually, or reject the mapping entirely.
>
> Once approved, that mapping is stored and used for all future data translations. This means the system gets smarter over time — the more an admin validates, the fewer items land in the queue."

---

## Slide 7: Conflict Resolution (1 minute)

> "What happens when both systems update the same record simultaneously? This is a real problem in two-way sync.
>
> We implement the **SWS-Timestamp-Wins** rule. Since the SWS is the modern, authoritative source, its most recent update takes precedence.
>
> In this example, the SWS updated at 14:30 UTC with the full name 'Rajesh Kumar Singh' and status 'approved'. The legacy system updated at 10:00 UTC with a shortened name and 'PENDING_VERIFICATION'. Our system detects 4 conflicting fields, resolves all of them in favor of SWS, and generates a full audit trail — every conflict is logged with both values and the resolution rule applied."

---

## Slide 8: Demo Results (45 seconds)

> "Here are the numbers from our live demo. 10 out of 10 fields mapped, 84.5% average confidence in fuzzy-only mode, translation completed in under 2 seconds, and zero data loss.
>
> The key insight: even without an LLM API key, the system works. The fuzzy matching with abbreviation expansion handles 60% of cases perfectly. Add the Groq LLM and confidence jumps to 94.2%. The LLM is an enhancer, not a dependency — the system is **feasible and deployable today**."

---

## Slide 9: Tech Stack (45 seconds)

> "Quick overview of our stack. LangGraph for the agentic pipeline, Groq for fast LLM inference, FastAPI for the REST backend, React with Tailwind for the dashboard, Express for the mock systems, and Docker Compose to tie it all together.
>
> 30 source files, approximately 7,000 lines of functional code, 3 Docker services, 9 API endpoints — all built and running."

---

## Slide 10: Impact & Scalability (1 minute)

> "Three things that make this production-viable:
>
> **Feasibility** — it works without modifying any existing system. It runs with or without LLM access. It deploys with a single Docker command.
>
> **Scalability** — adding a new department schema requires zero code changes. You just feed in the new schema and the agent generates mappings automatically. The mapping store grows as admins validate, making the system smarter over time.
>
> **Bharat Impact** — this can cut integration timelines from 6-18 months to days. Imagine rolling this out across 28 states, 50+ departments each. That's the scale we're targeting. And critically, it preserves the government's existing legacy investments — there's no expensive rip-and-replace."

---

## Slide 11: Thank You (30 seconds)

> "Thank you. Omni-Bridge AI — bridging the gap between legacy and modern governance.
>
> We have a live demo running right now that we're happy to walk you through, and all source code is available on GitHub. Happy to take questions."

---

## Q&A Preparation — Common Questions

**Q: How does it handle schemas with 100+ fields?**
> "The greedy matching algorithm scales linearly. For 100 fields, we'd have 10,000 candidate pairs to score — still completes in seconds. The LLM calls can be batched for efficiency."

**Q: What if the LLM is wrong?**
> "That's exactly why we have the confidence threshold and human-in-the-loop. The LLM never auto-applies anything it's unsure about. And human corrections are stored, so the same mistake doesn't repeat."

**Q: Can this work with non-JSON schemas like XML or CSV?**
> "The core similarity engine works on field names and descriptions — it's format-agnostic. We'd just need a parser layer to extract field metadata from XML/CSV schemas, which is straightforward to add."

**Q: How do you handle schema evolution — fields being added or removed?**
> "New fields in either schema will appear as 'UNMAPPED' in the translation results, flagging them for admin attention. The system handles this gracefully — it doesn't break, it just asks for help."

**Q: Why Groq instead of OpenAI?**
> "Groq offers free tier access with extremely fast inference — the llama-3.3-70b model on Groq is significantly faster than GPT-4. For a government deployment, you could also use an on-premise LLM for data sovereignty."
