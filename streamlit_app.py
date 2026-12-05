import altair as alt
import pandas as pd
import streamlit as st

CSV = "https://raw.githubusercontent.com/rfordatascience/tidytuesday/main/data/2020/2020-01-21/spotify_songs.csv"
SOURCE = "https://github.com/rfordatascience/tidytuesday/tree/main/data/2020/2020-01-21"
CODE = "https://github.com/shoirathi10/is445-spotify-final/blob/main/streamlit_app.py"
NAMES = {"rock": "Rock", "pop": "Pop", "edm": "EDM", "rap": "Rap", "latin": "Latin", "r&b": "R&B"}
st.set_page_config(page_title="Do rock songs really run longer?", layout="centered")


@st.cache_data
def load():
    data = pd.read_csv(CSV, usecols=["track_id", "playlist_genre", "duration_ms"])
    data = data.dropna().query("duration_ms > 0").drop_duplicates(["track_id", "playlist_genre"])
    data["genre"] = data.playlist_genre.map(NAMES)
    data["minutes"] = data.duration_ms / 60000
    return data


def clock(minutes):
    seconds = round(minutes * 60)
    return f"{seconds // 60}:{seconds % 60:02d}"


def display(chart):
    chart = chart.configure_axis(labelFontSize=14, titleFontSize=15).configure_view(stroke=None)
    st.altair_chart(chart, use_container_width=True)


def bars(table, field, title, axis, fmt):
    chart = alt.Chart(table).mark_bar(cornerRadiusEnd=4).encode(
        y=alt.Y("genre:N", sort="-x", title="Playlist genre"),
        x=alt.X(f"{field}:Q", title=title, axis=axis),
        color=alt.condition(alt.datum.genre == "Rock", alt.value("#147565"), alt.value("#708399")),
        tooltip=[alt.Tooltip("genre:N", title="Playlist genre"), alt.Tooltip(f"{field}:Q", title=title, format=fmt)],
    )
    display(chart.properties(height=220))
    st.caption(f"Chart by Shoi Rathi and Aidan Gilbert · [Chart code]({CODE}) · [Data]({SOURCE})")


st.title("Do rock songs really run longer?")
st.markdown("**By Shoi Rathi and Aidan Gilbert**")
st.write("When we think of a long songs Free Bird is one of the first ones that comes to mind. The guitar solo is a big reason people remember it and it is the reason why the song is so long, but we wanted to know how well a song like that represents rock in general. We want to know if you put on a rock playlist and then switched to pop or R&B, how much longer would a typical song actually be? We used tracks that were put into six Spotify playlist genres to find out.")

try:
    tracks = load()
except (OSError, ValueError):
    st.error("The Spotify data could not be loaded. Please refresh the page to try again.")
    st.stop()

summary = tracks.groupby("genre").minutes.agg(
    count="size", median="median", q1=lambda x: x.quantile(.25),
    q3=lambda x: x.quantile(.75), share=lambda x: x.gt(5).mean(),
).reset_index()
st.header("How long is a typical track?")
other = st.selectbox("Compare rock with another playlist genre", ["Pop", "R&B", "EDM", "Latin", "Rap"])
pair = summary[summary.genre.isin(["Rock", other])].copy()
for column in ["median", "q1", "q3"]:
    pair[column + "_clock"] = pair[column].map(clock)
tip = [alt.Tooltip("genre:N", title="Playlist genre"), alt.Tooltip("q1_clock:N", title="Lower quarter"),
       alt.Tooltip("median_clock:N", title="Middle song"), alt.Tooltip("q3_clock:N", title="Upper quarter")]
base = alt.Chart(pair).encode(y=alt.Y("genre:N", title="Playlist genre", sort=["Rock", other]), tooltip=tip)
band = base.mark_bar(size=36).encode(
    x=alt.X("q1:Q", title="Song length (minutes)", scale=alt.Scale(domain=[0, 6])),
    x2="q3:Q", color=alt.condition(alt.datum.genre == "Rock", alt.value("#147565"), alt.value("#708399")))
mark = base.mark_tick(color="white", opacity=1, thickness=4, size=36).encode(x="median:Q")
display((band + mark).properties(height=155))
st.caption("Each band covers the middle half of song lengths. The white line marks the middle song when tracks are sorted from shortest to longest. Hover for minutes and seconds.")
medians = summary.set_index("genre")["median"]
gap = round(60 * (medians["Rock"] - medians[other]))
st.write(f"The middle rock track runs **{clock(medians['Rock'])}**, compared with **{clock(medians[other])}** for {other}. That gives rock a lead of about **{gap} seconds**. Try switching between Pop and R&B to see how much the choice of playlist changes the answer.")

st.header("Who makes it past five minutes?")
st.write("The middle song tells us what a typical listen sounds like. For a listener who loves an extended outro, a different question matters. How often does a song keep playing after the five-minute mark?")
bars(summary, "share", "Tracks over five minutes (%)", alt.Axis(format=".0%"), ".1%")
st.write("Rock leads again. About 16 in every 100 rock tracks pass five minutes, compared with about 5 in every 100 pop tracks. Even in the rock playlists, though, a five-minute song is the exception.")

st.header("How many tracks are behind the comparison?")
bars(summary, "count", "Distinct tracks in each genre", alt.Axis(format="~s"), ",d")
st.write("One important detail that matters when looking at the comparision is how many songs we had for each genre. Rock had the fewest distinct tracks, so counting songs over five minutes would give the bigger groups a head start. To account for this we used percentages to make the comparison more fair. We also counted each track once per genre so the same song showing up on three rock playlists still counted as one rock track.")
st.write("So do rock songs really run longer than other genres? In the playlists we looked at rock had the longest typical track of the six genres, but what stood out to us was how close R&B came. The median rock track was about 26 seconds longer than pop’s and only about 5 seconds longer than R&B’s. If you switched from pop to rock the extra time becomes noticible. If you switched from R&B the difference could be looked over.")
st.markdown(f"**Data source** · TidyTuesday, Spotify Songs, January 21, 2020. [Dataset and field descriptions]({SOURCE}) · [Download the CSV]({CSV})")
