# 3-minute demo video: script & shot list
Record your screen with OBS, Zoom (record to computer), or Win+G / Cmd+Shift+5, with your voice-over.
Start: `streamlit run demo/app.py`. Fallback: `python demo/cli.py`. Rehearse once, then record in one take.

| Time | On screen | Say |
|---|---|---|
| 0:00–0:20 | Title slide or the app header "ClarifyCart" | "Shoppers rarely type complete requests. 'Something for the rain, not too expensive' leaves out the category, budget and features. Keyword search fails here. ClarifyCart is a shopping agent that completes incomplete requests." |
| 0:20–0:50 | Diagram or README pipeline section | "It runs five steps: parse what was said, predict what wasn't with confidence scores, decide whether to ask or act, retrieve with hybrid BM25 plus similarity search, and re-rank by predicted preferences. It explains every pick." |
| 0:50–1:35 | Type **jacket for monsoon, not too expensive** | "No category filter, no budget given. The agent understands jacket, infers waterproof from 'monsoon', and maps 'not too expensive' to a budget of about ₹5,000. Top picks are waterproof and under budget. On the right are its assumptions, so I can see and correct what it guessed." |
| 1:35–2:10 | Click **gaming laptop** | "Here a wrong guess would be costly, because laptop prices run from ₹34,000 to ₹165,000. So it asks one question about budget. I answer 'under 90k' and I get gaming laptops under that. It asks at most one question." |
| 2:10–2:30 | Click **I need a gift for my brother**, answer "headphones under 5000" | "When even the category is missing, it asks for that, and nothing else." |
| 2:30–2:55 | Open `outputs/metrics.md` | "On the dev set, keyword search gets about 46% of top results right. ClarifyCart without asking reaches 83%, and with its single clarifying question reaches 100%, asking on 29% of queries. These are numbers from our synthetic dev set; we are re-running on the official one." |
| 2:55–3:00 | Title slide | "ClarifyCart: fewer questions, better answers. Thank you." |

**Before you record:** if you run the official dev set, update the metrics numbers in the 2:30 line to match `outputs/metrics.md`.
