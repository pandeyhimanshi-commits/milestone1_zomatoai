"""FastAPI app for Phase 2 + Phase 3 + Phase 4 backend flow."""

from __future__ import annotations

import sqlite3
from urllib.parse import quote

from fastapi import FastAPI
from fastapi.responses import HTMLResponse

from paths import default_sqlite_db_path
from phase2.normalize import to_user_preference
from phase2.schemas import RecommendationRequest
from phase3.llm_config import load_gemini_api_key
from phase3.retrieval import retrieve_candidates
from phase4.engine import generate_llm_recommendations
from phase4.schemas import Phase4RecommendationResponse

app = FastAPI(title="Zomato AI Recommender API", version="0.4.0")


def _load_bangalore_localities() -> list[str]:
    """Load all available Bangalore localities from Phase 1 SQLite output."""
    db_path = default_sqlite_db_path()
    fallback = [
        "Banashankari",
        "Indiranagar",
        "Koramangala",
        "Jayanagar",
        "Whitefield",
        "HSR",
        "Malleshwaram",
        "Marathahalli",
        "BTM",
        "Brigade Road",
    ]
    if not db_path.exists():
        return fallback

    localities: set[str] = set()
    with sqlite3.connect(db_path) as connection:
        queries = [
            "SELECT DISTINCT city FROM restaurants WHERE city IS NOT NULL AND TRIM(city) != ''",
            "SELECT DISTINCT area FROM restaurants WHERE area IS NOT NULL AND TRIM(area) != ''",
        ]
        for query in queries:
            for (value,) in connection.execute(query).fetchall():
                text = str(value).strip()
                if text and text.lower() != "nan":
                    localities.add(text)

    return sorted(localities) if localities else fallback


def _build_locality_options() -> str:
    return "\n".join([f'<option value="{loc}">{loc}</option>' for loc in _load_bangalore_localities()])


def _svg_data_uri(emoji: str, bg: str) -> str:
    svg = f"""<svg xmlns='http://www.w3.org/2000/svg' width='240' height='240'>
<rect width='100%' height='100%' rx='24' fill='{bg}'/>
<text x='50%' y='54%' dominant-baseline='middle' text-anchor='middle' font-size='120'>{emoji}</text>
</svg>"""
    return f"data:image/svg+xml;utf8,{quote(svg)}"


def _brand_logo_data_uri(name: str, bg: str) -> str:
    initials = "".join([part[0] for part in name.replace("'", "").split() if part])[:2].upper()
    svg = f"""<svg xmlns='http://www.w3.org/2000/svg' width='240' height='240'>
<rect width='100%' height='100%' rx='28' fill='{bg}'/>
<text x='50%' y='46%' dominant-baseline='middle' text-anchor='middle' font-size='82' font-weight='700' fill='#ffffff'>{initials}</text>
<text x='50%' y='76%' dominant-baseline='middle' text-anchor='middle' font-size='26' font-weight='600' fill='#ffffff'>{name}</text>
</svg>"""
    return f"data:image/svg+xml;utf8,{quote(svg)}"

UI_HTML = """
<!doctype html>
<html>
<head>
  <meta charset="utf-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1"/>
  <title>Zomato AI Recommender</title>
  <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;600;700;800&family=Be+Vietnam+Pro:wght@400;500;600&display=swap" rel="stylesheet"/>
  <style>
    * { box-sizing: border-box; }
    body { margin: 0; background: #f4f4f5; color: #27272a; font-family: "Be Vietnam Pro", Arial, sans-serif; }
    .page { max-width: 1280px; margin: 0 auto; min-height: 100vh; background: #f5f5f5; }
    .topbar { height: 62px; background: #f3f4f6; display: flex; align-items: center; justify-content: space-between; padding: 0 26px; border-bottom: 1px solid #e5e7eb; }
    .brand { font-family: "Plus Jakarta Sans", sans-serif; font-weight: 800; color: #ef4444; font-size: 26px; }
    .brand small { color: #374151; font-size: 24px; font-weight: 700; }
    .nav { display: flex; gap: 22px; font-size: 13px; color: #6b7280; }
    .nav .active { color: #ef4444; font-weight: 700; }
    .hero-bg { height: 180px; background: linear-gradient(rgba(0,0,0,.5), rgba(0,0,0,.5)), url("https://images.unsplash.com/photo-1504674900247-0877df9cc836?w=1600&auto=format&fit=crop") center/cover no-repeat; position: relative; }
    .hero-title { position: absolute; inset: 0; display: grid; place-items: center; color: #111827; font-family: "Plus Jakarta Sans", sans-serif; font-size: 36px; font-weight: 800; text-align: center; text-shadow: 0 1px 0 rgba(255,255,255,.4); }
    .main { position: relative; margin-top: -108px; padding: 0 16px 24px; }
    .panel { max-width: 560px; margin: 0 auto; background: #fff; border-radius: 16px; box-shadow: 0 16px 40px rgba(0,0,0,.35); padding: 18px; }
    .panel h2 { margin: 0 0 12px; font-family: "Plus Jakarta Sans", sans-serif; font-size: 38px; line-height: 1.15; color: #27272a; }
    .search-row { display: grid; grid-template-columns: 1fr 82px; gap: 8px; }
    .search-row input { border: 1px solid #e5e7eb; border-radius: 8px; padding: 10px 12px; font-size: 13px; }
    .send { border: none; border-radius: 8px; background: #ef4444; color: #fff; font-weight: 700; }
    .chips { display: flex; flex-wrap: wrap; gap: 6px; margin: 10px 0; }
    .chip { border: 1px solid #e5e7eb; background: #fafafa; border-radius: 999px; padding: 5px 10px; font-size: 11px; color: #6b7280; }
    .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
    .field label { display: block; margin-bottom: 4px; font-size: 10px; text-transform: uppercase; letter-spacing: .05em; color: #9ca3af; font-weight: 700; }
    .field input, .field select { width: 100%; border: 1px solid #e5e7eb; border-radius: 8px; padding: 9px 10px; font-size: 12px; }
    .more { margin: 10px 0; font-size: 12px; color: #6b7280; }
    .cta { width: 100%; border: none; border-radius: 8px; padding: 12px; background: #ef4444; color: #fff; font-weight: 800; }
    .feed { margin-top: 18px; filter: none; }
    .feed-title { display: flex; justify-content: space-between; align-items: center; font-family: "Plus Jakarta Sans", sans-serif; font-weight: 800; font-size: 28px; margin: 8px 0 14px; color: #27272a; }
    .feed-title small { font-size: 12px; color: #ef4444; }
    .cards { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px; }
    .card { background: #fff; border-radius: 14px; overflow: hidden; box-shadow: 0 2px 8px rgba(0,0,0,.08); }
    .card-img { height: 165px; position: relative; }
    .card-img img { width: 100%; height: 100%; object-fit: cover; display: block; }
    .rating { position: absolute; right: 8px; top: 8px; background: rgba(255,255,255,.96); border-radius: 999px; padding: 2px 8px; font-size: 11px; font-weight: 700; }
    .offer { position: absolute; left: 8px; bottom: 8px; background: #b91c1c; color: #fff; border-radius: 999px; padding: 3px 8px; font-size: 10px; font-weight: 700; }
    .card-body { padding: 10px; }
    .card-head { display: flex; justify-content: space-between; font-family: "Plus Jakarta Sans", sans-serif; font-weight: 700; gap: 8px; }
    .price { font-size: 12px; color: #ef4444; white-space: nowrap; }
    .meta { margin-top: 4px; color: #6b7280; font-size: 11px; }
    .foot { margin-top: 8px; display: flex; justify-content: space-between; color: #6b7280; font-size: 11px; }
    .view { color: #ef4444; font-weight: 700; }
    .results { max-width: 560px; margin: 14px auto 0; background: #fff; border-radius: 12px; padding: 12px; box-shadow: 0 2px 8px rgba(0,0,0,.08); }
    .result-title { font-family: "Plus Jakarta Sans", sans-serif; font-size: 19px; font-weight: 800; margin-bottom: 8px; }
    .rec { border-left: 3px solid #2563eb; padding-left: 8px; margin: 8px 0; }
    .rec-title { font-family: "Plus Jakarta Sans", sans-serif; font-weight: 700; }
    .muted { color: #6b7280; font-size: 12px; }
    @media (max-width: 960px) {
      .cards { grid-template-columns: 1fr; }
      .panel h2 { font-size: 30px; }
      .hero-title { font-size: 28px; }
    }
  </style>
</head>
<body>
  <div class="page">
    <header class="topbar">
      <div class="brand">zomato <small>AI</small></div>
      <div class="nav">
        <span class="active">Home</span>
        <span>Dining Out</span>
        <span>Delivery</span>
        <span>Profile</span>
      </div>
    </header>
    <section class="hero-bg"><div class="hero-title">Find Your Perfect Meal with Zomato AI</div></section>
    <main class="main">
      <section class="panel">
        <h2>Find Your Perfect Meal with Zomato AI</h2>
        <form id="reco-form">
          <div class="search-row">
            <input id="prefs_query" placeholder="🍴 Hi! What are you craving today?" />
            <button class="send" type="button" onclick="void(0)">Send</button>
          </div>
          <div class="chips">
            <span class="chip">Italian</span><span class="chip">Spicy</span><span class="chip">Dessert</span><span class="chip">Near Me</span>
          </div>
          <div class="grid">
            <div class="field"><label>Locality</label><select id="location" required>__LOCALITY_OPTIONS__</select></div>
            <div class="field"><label>Cuisine</label><select id="cuisine">
              <option value="" selected>(e.g. North Indian)</option>
              <option value="North Indian">North Indian</option><option value="Chinese">Chinese</option><option value="Italian">Italian</option>
              <option value="Mughlai">Mughlai</option><option value="South Indian">South Indian</option><option value="Fast Food">Fast Food</option>
              <option value="Biryani">Biryani</option><option value="Street Food">Street Food</option><option value="Cafe">Cafe</option><option value="Desserts">Desserts</option>
            </select></div>
            <div class="field"><label>Budget (Max ₹ for two)</label><input id="max_budget" type="number" min="100" step="50" value="1000" /></div>
            <div class="field"><label>Specific Cravings</label><input id="prefs" placeholder="e.g. Biryani, Butter Chicken"/></div>
          </div>
          <div class="more">▶ More options</div>
          <button class="cta" type="submit">Get Recommendations</button>
        </form>
      </section>

      <section class="feed">
        <div class="feed-title">Popular Restaurants near you <small>See all</small></div>
        <div class="cards">
          <div class="card"><div class="card-img"><img src="https://images.unsplash.com/photo-1559339352-11d035aa65de?w=800&auto=format&fit=crop"/><div class="rating">★ 4.3</div><div class="offer">PRO OFFERS</div></div><div class="card-body"><div class="card-head"><div>The Crimson Kitchen</div><div class="price">₹900 for two</div></div><div class="meta">Continental, Italian, Fusion • Upper East Side</div><div class="foot"><span>⏱ 25-30 mins</span><span class="view">View Menu</span></div></div></div>
          <div class="card"><div class="card-img"><img src="https://images.unsplash.com/photo-1496116218417-1a781b1c416c?w=800&auto=format&fit=crop"/><div class="rating">★ 4.5</div></div><div class="card-body"><div class="card-head"><div>Silk Road Umami</div><div class="price">₹650 for two</div></div><div class="meta">Asian, Chinese, Dim Sum • Midtown</div><div class="foot"><span>⏱ 22-28 mins</span><span class="view">View Menu</span></div></div></div>
          <div class="card"><div class="card-img"><img src="https://images.unsplash.com/photo-1546793665-c74683f339c1?w=800&auto=format&fit=crop"/><div class="rating">★ 4.5</div></div><div class="card-body"><div class="card-head"><div>The Green Leaf</div><div class="price">₹1260 for two</div></div><div class="meta">Healthy, Vegan, Organic • Brooklyn</div><div class="foot"><span>⏱ 35-40 mins</span><span class="view">View Menu</span></div></div></div>
        </div>
      </section>

      <section id="result" class="results"><span class="muted">Top recommendations will appear here.</span></section>
    </main>
  </div>

  <script>
    const form = document.getElementById("reco-form");
    const result = document.getElementById("result");

    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      result.innerHTML = "<span class='muted'>Loading...</span>";

      const selectedCuisine = document.getElementById("cuisine").value;
      const payload = {
        location: document.getElementById("location").value,
        max_budget: Number(document.getElementById("max_budget").value),
        cuisine: selectedCuisine ? [selectedCuisine] : [],
        min_rating: 3.8,
        additional_preferences: document.getElementById("prefs").value || document.getElementById("prefs_query").value
      };

      try {
        const res = await fetch("/recommendations", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload)
        });
        const data = await res.json();

        if (!res.ok) {
          result.innerHTML = "<h3>Error</h3><pre>" + JSON.stringify(data, null, 2) + "</pre>";
          return;
        }

        const recs = (data.recommendations || []).map((r, idx) => (
          "<div class='rec'><div class='rec-title'>" + (idx + 1) + ". " + r.restaurant_name + "</div>"
          + "<div>Rating: " + r.rating + " | Cost: " + (r.estimated_cost ?? "NA") + "</div>"
          + "<div>Cuisine: " + r.cuisine + "</div>"
          + "<div>" + r.explanation + "</div></div>"
        )).join("");

        result.innerHTML =
          "<div class='result-title'>Top Recommendations</div>"
          + (recs || "<span class='muted'>No recommendations returned.</span>");
      } catch (err) {
        result.innerHTML = "<h3>Request Failed</h3><pre>" + String(err) + "</pre>";
      }
    });
  </script>
</body>
</html>
"""


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/", response_class=HTMLResponse)
def ui() -> HTMLResponse:
    html = UI_HTML.replace("__LOCALITY_OPTIONS__", _build_locality_options())
    return HTMLResponse(content=html)


@app.post("/recommendations", response_model=Phase4RecommendationResponse)
def generate_recommendations(payload: RecommendationRequest) -> Phase4RecommendationResponse:
    preference, notes = to_user_preference(payload)
    candidates, fallback_trace = retrieve_candidates(preference)
    llm_used, llm_model, fallback_reason, llm_summary, recommendations = generate_llm_recommendations(
        preference=preference,
        candidates=candidates,
        gemini_api_key=load_gemini_api_key(),
    )
    return Phase4RecommendationResponse(
        preference=preference,
        normalization_notes=notes,
        fallback_trace=fallback_trace,
        candidate_count=len(candidates),
        candidates=candidates,
        llm_model=llm_model,
        llm_used=llm_used,
        fallback_reason=fallback_reason,
        llm_summary=llm_summary,
        recommendations=recommendations,
    )
