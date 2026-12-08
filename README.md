# Team Availability Tracker

A small dashboard that shows each team member as a card with an availability toggle.
The state is stored in a SQLite database, so it survives a page refresh and a server restart.

**Stack:** Python 3 · Flask · SQLite · plain HTML/CSS/JavaScript (no build step)

## Screenshots

| Desktop | Phone |
|---|---|
| ![Desktop](docs/desktop.png) | ![Phone](docs/phone.png) |

When a request fails, the toggle stays where it was and an error appears:

![Desktop error state](docs/desktop-error.png)

## Setup and run

You need Python 3.9 or newer.

```bash
git clone https://github.com/<your-username>/team-availability-tracker.git
cd team-availability-tracker

python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate

pip install -r requirements.txt
python app.py
```

Open <http://127.0.0.1:5000>. The database file `team.db` is created and filled with
7 sample members on first run. Delete `team.db` to reset to the sample data.

To use another port: `PORT=8000 python app.py` (Windows PowerShell: `$env:PORT=8000; python app.py`).

## Run the tests

```bash
python -m unittest discover -s tests -v
```

## API

| Method | Path | Body | Result |
|---|---|---|---|
| GET | `/members` | – | `200` list of `{id, name, role, available}` |
| PATCH | `/members/<id>` | `{"available": true}` | `200` updated member, `400` bad body, `404` unknown id |

## How it works

- `members` table: `id`, `name`, `role`, `available` (0 or 1, stored as a true/false value).
- The page keeps one list of members in memory. The cards **and** the "x of y available"
  count are both drawn from that list, so the count always matches the cards.
- When you click a toggle, the browser's own flip is blocked. The page sends
  `PATCH /members/<id>`, and the card only changes after the server answers with success.
  If the request fails (network error or an error status), the list is not touched, so the
  toggle stays in its old position and an error message is shown.
- While a request is in flight, that card's toggle is disabled to prevent double clicks.
- On load, the page calls `GET /members`, so refreshing always shows the saved states.

## Manual checks

1. **Refresh keeps state:** turn someone on, refresh: still on.
2. **Failed request:** stop the server (Ctrl+C), click a toggle: the toggle stays put and an error shows.
   (Or in browser DevTools, Network tab, set "Offline".)
3. **Count matches cards:** after any toggle, the number at the top equals the number of green cards.

## Project structure

```
app.py              Flask app, database setup, API
static/index.html   Page
static/style.css    Styles (responsive, green/grey cards)
static/app.js       Fetching, toggles, error handling
tests/test_api.py   API tests
docs/               Screenshots
```
