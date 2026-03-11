import statsapi
from datetime import datetime
from collections import defaultdict

teamID = 121  #NY Mets or any other team https://github.com/jasonlttl/gameday-api-docs/blob/master/team-information.md
SEASON = 2026
startdate = '03/01/2026'
enddate = '10/15/2026'
score_text ="0-0"
def fetch_schedule():
    # Regular season only
    schedule = statsapi.schedule(start_date=startdate,end_date=enddate, team=teamID)
    # Sort by game date just in case
    schedule.sort(key=lambda g: g['game_date'])
    return schedule

def compute_record(schedule):
    wins = 0
    losses = 0
    for g in schedule:
        if g['status'] != 'Final':
            continue
        home_id = g['home_id']
        away_id = g['away_id']
        home_score = g['home_score']
        away_score = g['away_score']

        if teamID == home_id:
            if home_score > away_score:
                wins += 1
            else:
                losses += 1
        elif teamID == away_id:
            if away_score > home_score:
                wins += 1
            else:
                losses += 1
    return wins, losses

def build_series(schedule):
    """
    Group consecutive games vs the same opponent into a 'series'.
    A new row starts whenever the opponent changes.
    """
    series_list = []
    current_series = None
    current_opponent_id = None

    for g in schedule:
        home_id = g['home_id']
        away_id = g['away_id']

        if home_id == teamID:
            opponent_id = away_id
            opponent_name = g['away_name']
            mets_is_home = True
        else:
            opponent_id = home_id
            opponent_name = g['home_name']
            mets_is_home = False

        if current_series is None or opponent_id != current_opponent_id:
            # Start a new series
            current_series = {
                'opponent_id': opponent_id,
                'opponent_name': opponent_name,
                'games': [],
                'start_date': g['game_date']
            }
            series_list.append(current_series)
            current_opponent_id = opponent_id

        # Determine game result and link
        status = g['status']
        is_final = status == 'Final'
        home_score = g['home_score']
        away_score = g['away_score']
        game_pk = g['game_id']  # statsapi uses 'game_id' as game_pk

        if is_final:
            if teamID == home_id:
                mets_score = home_score
                opp_score = away_score
            else:
                mets_score = away_score
                opp_score = home_score

            if mets_score > opp_score:
                result = 'win'
            else:
                result = 'loss'
            score_text = f"{mets_score}-{opp_score}"
        else:
            result = 'pending'
            score_text =  f"PREVIEW" #g['TBD']  # or just 'TBD'

        # MLB official game/preview page (gameday works for both)
        if is_final:
            url = f"https://www.mlb.com/gameday/{game_pk}"
        else:
            url = f"https://www.mlb.com/gameday/{game_pk}"

        game_entry = {
            'date': g['game_date'],
            'status': status,
            'is_final': is_final,
            'result': result,
            'score_text': score_text,
            'url': url,
            'mets_is_home': mets_is_home
        }
        current_series['games'].append(game_entry)

    # Sort series by first game date
    series_list.sort(key=lambda s: s['start_date'])
    return series_list

def generate_html(series_list, wins, losses):
    mets_logo_url = f"https://www.mlbstatic.com/team-logos/{teamID}.svg"

    html_parts = []
    html_parts.append("""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>New York Mets 2026 Schedule</title>
<style>
    body {
        font-family: Arial, sans-serif;
        background-color: #f5f5f5;
        margin: 0;
        padding: 0;
    }
    header {
        display: flex;
        align-items: center;
        padding: 16px 24px;
        background-color: #002d72; /* Mets blue */
        color: white;
    }
    header img {
        height: 60px;
        margin-right: 16px;
    }
    header h1 {
        margin: 0;
        font-size: 24px;
    }
    header .record {
        margin-left: auto;
        font-size: 18px;
        font-weight: bold;
    }
    .container {
        padding: 16px 24px 40px 24px;
    }
    table {
        border-collapse: collapse;
        width: 100%;
        background-color: white;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    th, td {
        padding: 8px 10px;
        text-align: center;
        border-bottom: 1px solid #ddd;
    }
    th {
        background-color: #eeeeee;
        font-weight: bold;
    }
    .opponent-cell {
        width: 160px;
        text-align: left;
        display: flex;
        align-items: center;
        gap: 8px;
        border-right: 1px solid #ddd;
    }
    .opponent-cell img {
        height: 32px;
        width: 32px;
        object-fit: contain;
    }
    .game-cell {
        min-width: 80px;
        cursor: pointer;
        transition: background-color 0.15s ease, transform 0.05s ease;
    }
    .game-cell a {
        display: block;
        text-decoration: none;
        color: inherit;
        padding: 6px 4px;
    }
    .game-cell.win {
        background-color: #d9f5dd; /* light green */
    }
    .game-cell.loss {
        background-color: #f8d6d6; /* light red */
    }
    .game-cell.pending {
        background-color: #f0f0f0;
    }
    .game-cell:hover {
        filter: brightness(0.97);
        transform: translateY(-1px);
    }
    .game-meta {
        font-size: 11px;
        color: #555;
    }
    .score-text {
        font-weight: bold;
        font-size: 13px;
    }
    @media (max-width: 768px) {
        .opponent-cell {
            width: 120px;
        }
        .game-cell {
            min-width: 70px;
        }
    }
</style>
</head>
<body>
""")

    html_parts.append(f"""
<header>
    <img src="{mets_logo_url}" alt="New York Mets Logo">
    <h1>New York Mets 2026 Regular Season Series View</h1>
    <div class="record">Record: {wins}-{losses}</div>
</header>
<div class="container">
    <table>
        <thead>
            <tr>
                <th>Opponent</th>
                <th colspan="20">Series Games</th>
            </tr>
        </thead>
        <tbody>
""")

    for series in series_list:
        opp_id = series['opponent_id']
        opp_name = series['opponent_name']
        opp_logo_url = f"https://www.mlbstatic.com/team-logos/{opp_id}.svg"

        html_parts.append("<tr>")
        # Opponent cell
        html_parts.append(f"""
            <td class="opponent-cell">
                <img src="{opp_logo_url}" alt="{opp_name} Logo">
                <span>{opp_name}</span>
            </td>
        """)

        # Game cells
        for game in series['games']:
            result_class = game['result']  # win / loss / pending
            date_str = datetime.strptime(game['date'], "%Y-%m-%d").strftime("%b %d")
            status = game['status']
            score_text = game['score_text']
            url = game['url']
            home_away = "vs" if game['mets_is_home'] else "@"

            html_parts.append(f"""
            <td class="game-cell {result_class}">
                <a href="{url}" target="_blank">
                    <div class="score-text">{score_text}</div>
                    <div class="game-meta">{home_away} {opp_name}<br>{date_str} • {status}</div>
                </a>
            </td>
            """)

        html_parts.append("</tr>")

    html_parts.append("""
        </tbody>
    </table>
</div>
</body>
</html>
""")

    return "".join(html_parts)

def main():
    schedule = fetch_schedule()
    wins, losses = compute_record(schedule)
    series_list = build_series(schedule)
    html = generate_html(series_list, wins, losses)

    output_file = "s:\\html\\mets_2026_schedule_v3.html"    # Webserver file locataion.
    with open(output_file, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"Generated {output_file}")

if __name__ == "__main__":
    main()
