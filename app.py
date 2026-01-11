import streamlit as st
import base64
import streamlit.components.v1 as components

# --- Song Class ---
class Song:
    def __init__(self, title, artist, audio_bytes=None, file_type=None):
        self.title = title
        self.artist = artist
        self.audio_bytes = audio_bytes
        self.file_type = file_type
        self.next_song = None

    def __str__(self):
        return f"{self.title} by {self.artist}"


# --- MusicPlaylist Class ---
class MusicPlaylist:
    def __init__(self):
        self.head = None
        self.current_song = None
        self.length = 0

    def add_song(self, title, artist, audio_bytes, file_type):
        new_song = Song(title, artist, audio_bytes, file_type)

        if self.head is None:
            self.head = new_song
            self.current_song = new_song
        else:
            current = self.head
            while current.next_song:
                current = current.next_song
            current.next_song = new_song

        self.length += 1
        st.success(f"Added: {new_song}")

    def display_playlist(self):
        songs = []
        current = self.head
        idx = 1
        while current:
            marker = "▶️ " if current == self.current_song else ""
            songs.append(f"{marker}{idx}. {current.title} - {current.artist}")
            current = current.next_song
            idx += 1
        return songs

    def play_current_song(self):
        if self.current_song and self.current_song.audio_bytes:
            st.session_state["now_playing"] = self.current_song
        else:
            st.warning("No song selected or audio file missing.")

    def next_song(self):
        if self.current_song and self.current_song.next_song:
            self.current_song = self.current_song.next_song
            self.play_current_song()
        else:
            st.warning("End of playlist.")

    def prev_song(self):
        if self.current_song == self.head or self.head is None:
            st.warning("Already at the first song.")
            return

        current = self.head
        while current.next_song != self.current_song:
            current = current.next_song
        self.current_song = current
        self.play_current_song()

    def delete_song(self, title):
        if self.head is None:
            st.error("Playlist is empty.")
            return

        if self.head.title == title:
            self.head = self.head.next_song
            self.current_song = self.head
            self.length -= 1
            st.success(f"Deleted: {title}")
            return

        prev = self.head
        current = self.head.next_song

        while current:
            if current.title == title:
                prev.next_song = current.next_song
                if self.current_song == current:
                    self.current_song = prev
                self.length -= 1
                st.success(f"Deleted: {title}")
                return
            prev = current
            current = current.next_song

        st.error("Song not found.")

    def get_length(self):
        return self.length


# --- Streamlit App ---
st.title("🎶 Music Playlist App")

if "playlist" not in st.session_state:
    st.session_state.playlist = MusicPlaylist()

# ===== Sidebar: Add Song =====
st.sidebar.header("Add New Song")

title = st.sidebar.text_input("Title")
artist = st.sidebar.text_input("Artist")
audio_file = st.sidebar.file_uploader(
    "Upload Audio File",
    type=["mp3", "wav", "ogg"]
)

if st.sidebar.button("Add Song to Playlist"):
    if title and artist and audio_file:
        audio_bytes = audio_file.read()
        file_type = audio_file.type
        st.session_state.playlist.add_song(
            title, artist, audio_bytes, file_type
        )
    else:
        st.sidebar.warning("Please provide title, artist, and audio file.")

# ===== Sidebar: Delete Song =====
st.sidebar.markdown("---")
st.sidebar.header("Delete Song")
delete_title = st.sidebar.text_input("Song Title to Delete")

if st.sidebar.button("Delete Song"):
    if delete_title:
        st.session_state.playlist.delete_song(delete_title)
    else:
        st.sidebar.warning("Please enter a song title.")

# ===== Main: Playlist =====
st.header("Your Current Playlist")

playlist = st.session_state.playlist.display_playlist()
if playlist:
    for song in playlist:
        st.write(song)
else:
    st.write("Playlist is empty. Add some songs from the sidebar!")

# ===== Playback Controls =====
st.markdown("---")
st.header("Playback Controls")

c1, c2, c3 = st.columns(3)

with c1:
    if st.button("⏪ Previous"):
        st.session_state.playlist.prev_song()

with c2:
    if st.button("▶️ Play Current"):
        st.session_state.playlist.play_current_song()

with c3:
    if st.button("⏩ Next"):
        st.session_state.playlist.next_song()

# ===== Bottom Audio Player =====
st.markdown("---")
st.subheader("🎧 Now Playing")

if "now_playing" in st.session_state:
    song = st.session_state["now_playing"]

    audio_base64 = base64.b64encode(song.audio_bytes).decode()

    audio_html = f"""
    <audio controls autoplay style="width: 100%; height: 55px;">
        <source src="data:{song.file_type};base64,{audio_base64}">
        Your browser does not support the audio element.
    </audio>
    """

    components.html(audio_html, height=90)
    st.caption(f"{song.title} — {song.artist}")
else:
    st.info("No song selected.")

st.markdown("---")
st.write(f"Total songs in playlist: {st.session_state.playlist.get_length()} song(s)")
