# Demo Video Script — Incident Response Agent Swarm

**Total Duration:** ~5-6 minutes  
**Tone:** Confident, technical but accessible, fast-paced (hackathon energy)

---

## [0:00 - 0:30] HOOK — The Problem

**SHOW:** A blank screen or a slide with "3 AM. PagerDuty fires. Your payments are down."

**SPEAK:**

> "Picture this — it's 3 AM, your payments service is throwing 500s, revenue is bleeding, and a single on-call engineer is alt-tabbing between Datadog, git log, Slack, and six different dashboards trying to figure out what went wrong.
>
> The problem isn't that the data doesn't exist — it's that no single human can correlate deploy history, error logs, metrics, dependency health, AND past incidents simultaneously in a crisis.
>
> So we built something that can."

---

## [0:30 - 1:00] INTRO — What We Built

**SHOW:** The dashboard in its idle state — clean dark UI, the "Trigger Incident" button visible.

**SPEAK:**

> "This is our Incident Response Agent Swarm. It's a parallel-first AI system that dispatches five specialist agents simultaneously — each one investigating a different dimension of the problem — then correlates their findings to identify root cause in under two minutes, not hours.
>
> Let me show you what happens when an incident fires."

---

## [1:00 - 1:15] TRIGGER THE INCIDENT

**ACTION:** Click the red "Trigger Incident" button.

**SHOW:** The incident banner appears (SEV-1, payments-service, error rate 23.5%).

**SPEAK:**

> "I'm triggering a critical alert — payments-service error rate has spiked to 23.5%, latency is through the roof, and the circuit breaker just opened. Every payment is failing."

---

## [1:15 - 3:15] THE SWARM IN ACTION (the money shot)

**SHOW:** All five agent cards light up simultaneously with the blue glow animation. Watch them complete one by one with suspicion levels filling in over the next ~2 minutes.

**SPEAK (as agents start — around 1:15):**

> "Watch — all five agents just launched in parallel. Each one has its own job:
>
> The Deploy Agent is checking what code shipped recently.  
> The Logs Agent is hunting for the error signature.  
> The Metrics Agent is quantifying the blast radius.  
> The Dependency Agent is checking if something upstream is broken.  
> And the History Agent is doing semantic search over our past incident postmortems in a vector database — real RAG, not keyword matching.
>
> These agents are reasoning over real data — logs, metrics, deploy records, dependency graphs — using an LLM. They're not just running keyword searches, they're actually reading and interpreting what they find."

**SPEAK (as first agents complete — around 2:00-2:15):**

> "The Metrics Agent just finished — it's confirmed the blast radius. 78x error rate increase, isolated to payments-service, CPU and memory are fine so it's not a resource issue.
>
> Now the Deploy Agent is back — 92% suspicion. It found a deploy that touched payment_validator.py just four minutes before the alert."

**SPEAK (as remaining agents complete — around 2:30-3:15):**

> "The Dependency Agent confirms all external services are healthy — this is an internal code problem, not upstream.
>
> Logs Agent is in — AttributeError in the exact file that was just deployed. That's two agents now pointing at the same file.
>
> And the History Agent — it searched our vector database of past postmortems and found a 59% similarity match to an incident from April 2023. Same service, same error pattern, same fix needed. That's the power of RAG."

---

## [3:15 - 4:00] THE CORRELATION — Why Swarm > Single Agent

**SHOW:** The Resolution Panel appears with root cause, confidence, evidence chain, suggested fix.

**SPEAK:**

> "Now here's what makes this a swarm and not just five independent scripts. The orchestrator just correlated findings ACROSS agents.
>
> The Deploy Agent found that deploy-2847 changed `payment_validator.py` four minutes before the alert.  
> The Logs Agent found an AttributeError — null reference — in that exact same file starting three minutes later.  
> The History Agent found a past incident from April — same service, same error pattern, same file — and it was fixed by rollback plus a null guard.
>
> Neither agent alone is conclusive. But the orchestrator sees: same file, timing match, historical precedent — and assigns 95% confidence that this deploy caused the outage.
>
> That's the thesis of the Agent Swarms theme. Correlation across parallel specialists beats a single agent trying to do everything."

---

## [4:00 - 4:30] THE SUGGESTED FIX + EVIDENCE TRAIL

**SHOW:** Scroll to the evidence chain and suggested fix on the Resolution Panel.

**SPEAK:**

> "It's not just telling us what's wrong — it gives us an evidence chain with specific deploy IDs, file paths, timestamps, and a concrete suggested fix: rollback deploy-2847 and add a null safety check on the metadata field.
>
> That's actionable. An engineer can execute that in sixty seconds."

---

## [4:30 - 5:00] TECHNICAL DEPTH — Quick Architecture Callout

**SHOW:** Briefly show the Timeline component at the bottom with all the events, or switch to a terminal showing the backend logs.

**SPEAK:**

> "Under the hood — this is Python with raw `asyncio.gather()`, not a framework. Five parallel LLM calls to Nvidia's Nemotron 550B via OpenRouter, a ChromaDB vector store for the RAG-powered history agent, a shared blackboard for inter-agent communication, and FastAPI with WebSocket streaming so the frontend lights up in real-time as agents report back.
>
> If confidence drops below 70% or agents conflict, the orchestrator triggers a second round — re-dispatching only the high-suspicion agents with additional context. Smart narrowing, not just brute force."

---

## [5:00 - 5:30] CLOSE — Why This Matters

**SHOW:** The completed dashboard — incident resolved, all agents green, resolution visible.

**SPEAK:**

> "What would take a human engineer 15-30 minutes of manual investigation, our swarm just did in under two minutes. But more importantly, it demonstrates that an AI agent swarm with actual parallel execution and cross-agent correlation can solve problems that no single agent can.
>
> Five perspectives. One coordinated diagnosis. That's the swarm."

---

## Key Tips for Recording

1. **Pre-warm the backend** — Make one test request before recording so the ChromaDB embedding model is loaded and the first LLM call doesn't have a cold start.

2. **Talk while agents work** — Agents take 1-2 minutes to complete. Use that time to explain what each agent does and why parallel matters. Don't leave dead air.

3. **Call out each agent as it finishes** — Narrate the suspicion levels as they appear: "90%... low... 85%..." This makes the wait feel intentional.

4. **Don't show the code** — Judges have the repo. The video is about the EXPERIENCE and the architecture story, not scrolling through files.

5. **Hit these 3 points for judges:**
   - Parallel execution (not sequential) — mention `asyncio.gather()` once
   - Cross-agent correlation (the smoking gun that needs 2+ agents)
   - Conditional round 2 (shows the system is adaptive, not just concurrent)

6. **Energy** — Hackathon demos reward confidence and pace. Don't hedge. Say "we built" not "we tried to build."

---

## If You Have Extra Time (stretch)

- Show the terminal with the backend processing (agent_started / agent_complete events printing)
- Mention the 66 passing test cases ("production-ready, not just a prototype")
- Show the RAG search: "The history agent found a 59% similarity match to a past incident from April — same service, same error type, same file"
