# Mets2026-Season-by-series
2026 MLB season schedule for NY Mets in series format

Python script the generates HTML to report the NY Mets season results by series.

Python can be updated to be used for any team by updating
```
teamID=121
```
with Team ID value from [Team Information](https://github.com/jasonlttl/gameday-api-docs/blob/master/team-information.md)

utilizes [MLB-StatsAPI](https://github.com/toddrob99/MLB-StatsAPI) to pull MLB data.

<img width="1971" height="1806" alt="New York Mets 2026 Schedule by series" src="https://github.com/user-attachments/assets/ebfee28d-fcef-4097-9483-e8257aebef63" />

ToDo/Improvments
* filter statsapi scedule results to JUST display 'R' Regular Season data
* add game time to preview cell
* add starting pitchers to preview cell
* setup cron job on webserver to run python each day to get updated page published


