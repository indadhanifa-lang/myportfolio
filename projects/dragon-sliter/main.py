import pygame, sys, random, os, json, math, tempfile, asyncio
from pygame.math import Vector2
from typing import Any
import struct

# Use a persistent temp directory for generated audio files to avoid permission issues
# In the browser (pygbag) use the pre-generated sounds in img/: generating them in WASM is too slow.
WEB = sys.platform == 'emscripten'
SND = '.ogg' if WEB else '.wav'  # browsers need OGG
AUDIO_CACHE_DIR = 'img' if WEB else os.path.join(tempfile.gettempdir(), 'dragon_slither_audio')
# wave builds the sounds on desktop. The browser runtime has no wave module, and a plain
# `import wave` makes pygbag try to download it, so load it only off the web.
wave: Any = None if WEB else __import__('wave')
os.makedirs(AUDIO_CACHE_DIR, exist_ok=True)

pygame.init()
pygame.mixer.pre_init(44100, -16, 2, 512)
pygame.mixer.init()


def load_font(size, bold=False):
    """Load the bundled font if available; otherwise fall back to a system font."""
    try:
        if os.path.exists('PoetsenOne-Regular.ttf'):
            return pygame.font.Font('PoetsenOne-Regular.ttf', size)
    except Exception:
        pass

    # Fallback: system font
    try:
        return pygame.font.SysFont('arial', size, bold=bold)
    except Exception:
        return pygame.font.Font(None, size)


def asset_path(filename):
    """Resolve an asset path from common folders so the game can run from anywhere."""
    try:
        if os.path.isabs(filename) and os.path.exists(filename):
            return filename
    except Exception:
        pass

    home = os.path.expanduser('~')
    script_dir = os.path.dirname(os.path.abspath(__file__))
    env_dir = os.environ.get('DRAGON_ASSET_DIR')

    search_dirs = [
        d for d in [
            env_dir,
            os.getcwd(),
            script_dir,
            os.path.join(script_dir, 'img'),
            os.path.join(script_dir, 'APPLICATION'),
            os.path.join(home, 'Downloads'),
            os.path.join(home, 'PycharmProjects', 'PythonProject', 'img'),
            os.path.join(home, 'Desktop', 'Hani', '.mimocode', 'Dragon Sliter', 'PycharmProjects', 'PythonProject'),
            os.path.join(home, 'Desktop', 'Hani', '.mimocode', 'Dragon Sliter', 'PycharmProjects', 'PythonProject', 'img'),
        ]
        if d
    ]

    for d in search_dirs:
        try:
            p = os.path.join(d, filename)
            if os.path.exists(p):
                return p
        except Exception:
            continue
    return filename


# ---------- BACKGROUND MUSIC SYSTEM ----------
def generate_menu_music(filename="menu_music.wav"):
    """Generate calm, mysterious menu music."""
    sample_rate = 44100
    duration = 10  # 10 second loop
    num_samples = sample_rate * duration

    # Mystical/calm frequencies (minor pentatonic for menu ambiance)
    frequencies = [130.81, 155.56, 174.61, 196.00, 233.08]  # C minor pentatonic

    samples = []
    for i in range(num_samples):
        t = i / sample_rate
        value = 0

        # Layer soft, ethereal tones
        for j, freq in enumerate(frequencies):
            # Slow amplitude modulation for dreamy effect
            amp_mod = 0.25 + 0.15 * math.sin(2 * math.pi * (0.05 + j * 0.02) * t)
            # Gentle detuning
            detune = 1.0 + 0.003 * math.sin(2 * math.pi * 0.3 * t)
            value += amp_mod * math.sin(2 * math.pi * freq * detune * t) * 0.12

        # Deep, mysterious drone
        value += 0.15 * math.sin(2 * math.pi * 65.41 * t)  # C2 drone
        value += 0.08 * math.sin(2 * math.pi * 98.00 * t)  # G2 fifth

        # Add subtle shimmer
        shimmer = 0.05 * math.sin(2 * math.pi * 523.25 * t) * math.sin(2 * math.pi * 0.5 * t)
        value += shimmer

        # Soft envelope at start/end for seamless loop
        fade_samples = sample_rate // 2  # 0.5 second fade
        if i < fade_samples:
            value *= i / fade_samples
        elif i > num_samples - fade_samples:
            value *= (num_samples - i) / fade_samples

        sample = int(max(-32767, min(32767, value * 32767 * 0.5)))
        samples.append(sample)

    with wave.open(filename, 'w') as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(sample_rate)
        for sample in samples:
            wav_file.writeframes(struct.pack('<h', sample))

    return filename


def generate_game_over_sound(filename="game_over.wav"):
    """Generate a dramatic game over sound effect."""
    sample_rate = 44100
    duration = 1.5  # Short dramatic sound
    num_samples = int(sample_rate * duration)

    samples = []
    for i in range(num_samples):
        t = i / sample_rate
        value = 0

        # Dramatic descending tone
        base_freq = 400 * (1 - t * 0.5)  # Descending from 400Hz to 200Hz
        value += 0.4 * math.sin(2 * math.pi * base_freq * t)

        # Low rumble
        rumble = 0.3 * math.sin(2 * math.pi * 60 * t)
        value += rumble * (1 - t / duration)  # Fade out

        # Dramatic impact at start
        if t < 0.2:
            impact = 0.5 * math.sin(2 * math.pi * 150 * t) * (1 - t / 0.2)
            value += impact

        # Eerie high tone
        value += 0.1 * math.sin(2 * math.pi * 800 * t) * (1 - t / duration)

        # Overall envelope (quick attack, slow decay)
        if t < 0.05:
            envelope = t / 0.05
        else:
            envelope = 1 - (t - 0.05) / (duration - 0.05)

        value *= envelope

        sample = int(max(-32767, min(32767, value * 32767 * 0.7)))
        samples.append(sample)

    with wave.open(filename, 'w') as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(sample_rate)
        for sample in samples:
            wav_file.writeframes(struct.pack('<h', sample))

    return filename


def generate_fire_breath_sound(filename="fire_breath.wav"):
    """Generate a short 'whoosh + crackle' fire-breath sound effect."""
    sample_rate = 44100
    duration = 0.55
    num_samples = int(sample_rate * duration)

    samples = []
    lp = 0.0
    for i in range(num_samples):
        t = i / sample_rate

        # Envelope: quick attack, medium decay
        attack = min(1.0, t / 0.04)
        decay = max(0.0, 1.0 - (t / duration))
        env = (attack ** 1.2) * (decay ** 1.6)

        # Airy whoosh: low-passed noise + a soft low tone
        noise = (random.random() * 2.0 - 1.0)
        lp = lp * 0.965 + noise * 0.035
        whoosh = lp * 0.75
        tone = 0.12 * math.sin(2 * math.pi * (110 + 40 * math.sin(2 * math.pi * 2.0 * t)) * t)

        # Crackle: sparse spikes
        crackle = 0.0
        if random.random() > 0.992:
            crackle = (random.random() * 2.0 - 1.0) * 0.9
        if random.random() > 0.996:
            crackle += (random.random() * 2.0 - 1.0) * 1.1

        value = (whoosh + tone + crackle) * env

        # Gentle fade to avoid clicks
        if t > duration - 0.05:
            value *= max(0.0, (duration - t) / 0.05)

        sample = int(max(-32767, min(32767, value * 32767 * 0.9)))
        samples.append(sample)

    with wave.open(filename, 'w') as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(sample_rate)
        for sample in samples:
            wav_file.writeframes(struct.pack('<h', sample))

    return filename


def generate_menu_move_sound(filename="menu_move.wav"):
    """Generate a short UI navigation 'tick' sound for menu selection changes."""
    sample_rate = 44100
    duration = 0.085
    num_samples = int(sample_rate * duration)

    samples = []
    for i in range(num_samples):
        t = i / sample_rate

        # Quick click: two close tones + tiny noise, with fast decay
        env = math.exp(-t * 45.0)
        tone1 = math.sin(2 * math.pi * 860.0 * t)
        tone2 = math.sin(2 * math.pi * 1240.0 * t)
        noise = (random.random() * 2.0 - 1.0) * 0.18
        value = (0.55 * tone1 + 0.35 * tone2 + noise) * env

        # Small fade-in to avoid click at start
        if t < 0.004:
            value *= (t / 0.004)

        sample = int(max(-32767, min(32767, value * 32767 * 0.45)))
        samples.append(sample)

    with wave.open(filename, 'w') as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(sample_rate)
        for sample in samples:
            wav_file.writeframes(struct.pack('<h', sample))

    return filename





def generate_game_music_forest(filename="game_music_forest.wav"):
    """Generate chill Forest music - peaceful nature, gentle vibes."""
    sample_rate = 44100
    duration = 10  # Longer loop for relaxed feel
    num_samples = sample_rate * duration

    samples = []
    for i in range(num_samples):
        t = i / sample_rate
        value = 0

        # Gentle bass pulse (soft heartbeat of the forest)
        bass_mod = 0.5 + 0.5 * math.sin(2 * math.pi * 0.5 * t)
        value += 0.2 * bass_mod * math.sin(2 * math.pi * 82.41 * t)  # E2
        value += 0.1 * bass_mod * math.sin(2 * math.pi * 110.00 * t)  # A2

        # Warm lo-fi pad (dreamy forest atmosphere)
        pad_freqs = [164.81, 196.00, 246.94, 329.63]  # E3, G3, B3, E4
        for j, freq in enumerate(pad_freqs):
            pad_amp = 0.08 * (0.7 + 0.3 * math.sin(2 * math.pi * (0.1 + j * 0.05) * t))
            # Slight detuning for warmth
            detune = 1 + 0.002 * math.sin(2 * math.pi * (0.3 + j * 0.1) * t)
            value += pad_amp * math.sin(2 * math.pi * freq * detune * t)

        # Soft melodic arpeggio (peaceful)
        arp_freqs = [329.63, 392.00, 493.88, 587.33, 493.88, 392.00]  # E4, G4, B4, D5...
        arp_idx = int((t * 0.8) % len(arp_freqs))
        arp_amp = 0.1 * (0.5 + 0.5 * math.sin(2 * math.pi * 0.25 * t))
        value += arp_amp * math.sin(2 * math.pi * arp_freqs[arp_idx] * t)

        # Gentle bird-like twinkles (rare, soft)
        if random.random() > 0.995:
            twinkle_freq = 1200 + random.random() * 800
            value += 0.04 * math.sin(2 * math.pi * twinkle_freq * t)

        # Soft wind texture
        wind = 0.02 * math.sin(2 * math.pi * (200 + 50 * math.sin(2 * math.pi * 0.1 * t)) * t)
        value += wind * (0.5 + 0.5 * math.sin(2 * math.pi * 0.15 * t))

        # Dreamy high shimmer
        shimmer = 0.04 * math.sin(2 * math.pi * 659.25 * t) * math.sin(2 * math.pi * 0.2 * t)
        value += shimmer

        # Fade
        fade_samples = sample_rate // 2
        if i < fade_samples:
            value *= i / fade_samples
        elif i > num_samples - fade_samples:
            value *= (num_samples - i) / fade_samples

        sample = int(max(-32767, min(32767, value * 32767 * 0.6)))
        samples.append(sample)

    with wave.open(filename, 'w') as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(sample_rate)
        for sample in samples:
            wav_file.writeframes(struct.pack('<h', sample))

    return filename


def generate_game_music_ice(filename="game_music_ice.wav"):
    """Generate chill Ice music - crystalline, serene, winter calm."""
    sample_rate = 44100
    duration = 10
    num_samples = sample_rate * duration

    samples = []
    for i in range(num_samples):
        t = i / sample_rate
        value = 0

        # Slow, deep bass (frozen stillness)
        bass_mod = 0.5 + 0.5 * math.sin(2 * math.pi * 0.3 * t)
        value += 0.15 * bass_mod * math.sin(2 * math.pi * 55.00 * t)  # A1
        value += 0.1 * bass_mod * math.sin(2 * math.pi * 73.42 * t)  # D2

        # Crystal pad (ethereal, cold but beautiful)
        crystal_freqs = [220.00, 293.66, 369.99, 440.00]  # A3, D4, F#4, A4
        for j, freq in enumerate(crystal_freqs):
            crystal_amp = 0.09 * (0.6 + 0.4 * math.sin(2 * math.pi * (0.08 + j * 0.03) * t))
            vibrato = 1 + 0.003 * math.sin(2 * math.pi * 4 * t)
            value += crystal_amp * math.sin(2 * math.pi * freq * vibrato * t)

        # Gentle bell chimes (sparse, meditative)
        chime_freqs = [880.00, 1046.50, 1318.51]  # A5, C6, E6
        for j, freq in enumerate(chime_freqs):
            chime_trigger = math.sin(2 * math.pi * (0.15 + j * 0.1) * t)
            if chime_trigger > 0.9:
                decay = max(0, 1 - ((t * 2) % 1))
                value += 0.06 * decay * math.sin(2 * math.pi * freq * t)

        # Soft arpeggio (floating ice crystals)
        ice_arp = [440.00, 554.37, 659.25, 880.00, 659.25, 554.37]  # A4, C#5, E5, A5...
        ice_idx = int((t * 0.6) % len(ice_arp))
        ice_amp = 0.08 * (0.5 + 0.5 * math.sin(2 * math.pi * 0.2 * t))
        value += ice_amp * math.sin(2 * math.pi * ice_arp[ice_idx] * t)

        # Gentle breeze
        breeze = 0.025 * math.sin(2 * math.pi * (300 + 80 * math.sin(2 * math.pi * 0.08 * t)) * t)
        value += breeze

        # High shimmer (starlight on snow)
        value += 0.03 * math.sin(2 * math.pi * 1760.00 * t) * math.sin(2 * math.pi * 0.15 * t)

        # Fade
        fade_samples = sample_rate // 2
        if i < fade_samples:
            value *= i / fade_samples
        elif i > num_samples - fade_samples:
            value *= (num_samples - i) / fade_samples

        sample = int(max(-32767, min(32767, value * 32767 * 0.6)))
        samples.append(sample)

    with wave.open(filename, 'w') as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(sample_rate)
        for sample in samples:
            wav_file.writeframes(struct.pack('<h', sample))

    return filename


def generate_game_music_lava(filename="game_music_lava.wav"):
    """Generate chill Lava music - warm, glowing, cozy fire ambiance."""
    sample_rate = 44100
    duration = 10
    num_samples = sample_rate * duration

    samples = []
    for i in range(num_samples):
        t = i / sample_rate
        value = 0

        # Warm bass pulse (gentle heat)
        bass_mod = 0.5 + 0.5 * math.sin(2 * math.pi * 0.4 * t)
        value += 0.18 * bass_mod * math.sin(2 * math.pi * 65.41 * t)  # C2
        value += 0.12 * bass_mod * math.sin(2 * math.pi * 98.00 * t)  # G2

        # Warm, rich pad (cozy fire glow)
        warm_freqs = [196.00, 246.94, 293.66, 392.00]  # G3, B3, D4, G4
        for j, freq in enumerate(warm_freqs):
            warm_amp = 0.1 * (0.6 + 0.4 * math.sin(2 * math.pi * (0.12 + j * 0.04) * t))
            detune = 1 + 0.002 * math.sin(2 * math.pi * (0.2 + j * 0.08) * t)
            value += warm_amp * math.sin(2 * math.pi * freq * detune * t)

        # Soft crackling texture (distant campfire)
        if random.random() > 0.98:
            crackle_freq = 800 + random.random() * 600
            value += 0.03 * math.sin(2 * math.pi * crackle_freq * t)

        # Gentle melodic flow (ember dance)
        ember_freqs = [392.00, 440.00, 493.88, 587.33, 659.25, 587.33, 493.88, 440.00]
        ember_idx = int((t * 0.7) % len(ember_freqs))
        ember_amp = 0.09 * (0.5 + 0.5 * math.sin(2 * math.pi * 0.18 * t))
        value += ember_amp * math.sin(2 * math.pi * ember_freqs[ember_idx] * t)

        # Soft low hum (magma flow, peaceful)
        hum = 0.06 * math.sin(2 * math.pi * 80 * t) * (0.7 + 0.3 * math.sin(2 * math.pi * 0.25 * t))
        value += hum

        # Golden shimmer (warm light)
        value += 0.04 * math.sin(2 * math.pi * 784.00 * t) * math.sin(2 * math.pi * 0.22 * t)

        # Fade
        fade_samples = sample_rate // 2
        if i < fade_samples:
            value *= i / fade_samples
        elif i > num_samples - fade_samples:
            value *= (num_samples - i) / fade_samples

        sample = int(max(-32767, min(32767, value * 32767 * 0.6)))
        samples.append(sample)

    with wave.open(filename, 'w') as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(sample_rate)
        for sample in samples:
            wav_file.writeframes(struct.pack('<h', sample))

    return filename


def load_or_generate_music(music_type):
    """Load existing music file or generate new one."""
    if music_type == 'menu':
        basenames = ['menu_music' + SND]
        generate_func = generate_menu_music
    elif music_type == 'Forest':
        basenames = ['game_music_forest' + SND]
        generate_func = generate_game_music_forest
    elif music_type == 'Ice':
        basenames = ['game_music_ice' + SND]
        generate_func = generate_game_music_ice
    elif music_type == 'Lava':
        basenames = ['game_music_lava' + SND]
        generate_func = generate_game_music_lava
    else:  # fallback
        basenames = ['game_music_forest' + SND]
        generate_func = generate_game_music_forest

    cache_path = os.path.join(AUDIO_CACHE_DIR, basenames[0])

    # Use cached file if it already exists
    if os.path.exists(cache_path):
        return cache_path

    # Generate new music to the cache directory
    try:
        return generate_func(cache_path)
    except Exception as e:
        print(f"Could not generate {music_type} music: {e}")
        return None


def init_music_system():
    """Initialize the music system and generate music files if needed."""
    global menu_music_file, theme_music_files, current_music_type

    menu_music_file = load_or_generate_music('menu')
    # Load music for each theme
    theme_music_files = {
        'Forest': load_or_generate_music('Forest'),
        'Ice': load_or_generate_music('Ice'),
        'Lava': load_or_generate_music('Lava')
    }
    current_music_type = None


def play_music(music_type, theme=None):
    """Switch to and play specified music type ('menu' or theme name like 'Forest', 'Ice', 'Lava')."""
    global music_playing, current_music_type

    # Determine the actual music key
    if music_type == 'menu':
        music_key = 'menu'
        music_file = menu_music_file
    elif music_type == 'game' and theme:
        music_key = f'game_{theme}'
        music_file = theme_music_files.get(theme)
    elif music_type in theme_music_files:
        music_key = f'game_{music_type}'
        music_file = theme_music_files.get(music_type)
    else:
        # Fallback to Forest theme
        music_key = 'game_Forest'
        music_file = theme_music_files.get('Forest')

    if current_music_type == music_key and music_playing:
        return  # Already playing this music

    if music_file and os.path.exists(music_file):
        try:
            pygame.mixer.music.load(music_file)
            pygame.mixer.music.set_volume(music_volume)
            pygame.mixer.music.play(-1)  # Loop indefinitely
            music_playing = True
            current_music_type = music_key
        except Exception as e:
            print(f"Could not play {music_key} music: {e}")


def toggle_music():
    """Toggle background music on/off."""
    global music_playing
    if music_playing:
        pygame.mixer.music.pause()
        music_playing = False
    else:
        pygame.mixer.music.unpause()
        music_playing = True


def set_music_volume(volume):
    """Set music volume (0.0 to 1.0)."""
    global music_volume, music_muted, music_prev_volume
    music_volume = max(0.0, min(1.0, volume))
    pygame.mixer.music.set_volume(music_volume)

    # Treat volume==0 as muted (shows X on icon)
    if music_volume > 0.0001:
        music_prev_volume = music_volume
        music_muted = False
    else:
        music_muted = True


def set_sfx_volume(volume):
    """Set sound effects volume (0.0 to 1.0)."""
    global sfx_volume, sfx_muted, sfx_prev_volume, game_over_sound, fire_breath_sound, menu_move_sound
    sfx_volume = max(0.0, min(1.0, volume))
    try:
        if game_over_sound:
            game_over_sound.set_volume(sfx_volume)
        if fire_breath_sound:
            fire_breath_sound.set_volume(sfx_volume)
        if menu_move_sound:
            menu_move_sound.set_volume(sfx_volume)
    except Exception:
        pass

    # Treat volume==0 as muted (shows X on icon)
    if sfx_volume > 0.0001:
        sfx_prev_volume = sfx_volume
        sfx_muted = False
    else:
        sfx_muted = True


def toggle_music_mute():
    global music_muted
    if music_muted:
        # Restore to previous non-zero volume
        set_music_volume(music_prev_volume if music_prev_volume > 0.0001 else 0.3)
    else:
        set_music_volume(0.0)


def toggle_sfx_mute():
    global sfx_muted
    if sfx_muted:
        set_sfx_volume(sfx_prev_volume if sfx_prev_volume > 0.0001 else 0.6)
    else:
        set_sfx_volume(0.0)


# Music state
music_playing = False
music_volume = 0.3  # 30% volume by default
music_prev_volume = music_volume
music_muted = False
# Sound effects state
sfx_volume = 0.6  # 60% volume by default
sfx_prev_volume = sfx_volume
sfx_muted = False
menu_music_file = None
theme_music_files = {}  # Dictionary of theme -> music file
current_music_type = None
game_over_sound = None
fire_breath_sound = None
menu_move_sound = None

# Initialize music system
init_music_system()


# Initialize game over sound
def init_game_over_sound():
    """Load or generate the game over sound effect."""
    global game_over_sound
    sound_file = os.path.join(AUDIO_CACHE_DIR, 'game_over' + SND)
    if not os.path.exists(sound_file):
        generate_game_over_sound(sound_file)
    try:
        game_over_sound = pygame.mixer.Sound(sound_file)
        game_over_sound.set_volume(sfx_volume)
    except Exception as e:
        print(f"Could not load game over sound: {e}")
        game_over_sound = None


init_game_over_sound()


def init_fire_breath_sound():
    """Load or generate the fire-breath sound effect."""
    global fire_breath_sound
    sound_file = os.path.join(AUDIO_CACHE_DIR, 'fire_breath' + SND)
    if not os.path.exists(sound_file):
        generate_fire_breath_sound(sound_file)
    try:
        fire_breath_sound = pygame.mixer.Sound(sound_file)
        fire_breath_sound.set_volume(sfx_volume)
    except Exception as e:
        print(f"Could not load fire breath sound: {e}")
        fire_breath_sound = None


init_fire_breath_sound()


def init_menu_move_sound():
    """Load or generate the menu navigation sound effect."""
    global menu_move_sound
    sound_file = os.path.join(AUDIO_CACHE_DIR, 'menu_move' + SND)
    if not os.path.exists(sound_file):
        generate_menu_move_sound(sound_file)
    try:
        menu_move_sound = pygame.mixer.Sound(sound_file)
        menu_move_sound.set_volume(sfx_volume)
    except Exception as e:
        print(f"Could not load menu move sound: {e}")
        menu_move_sound = None


def play_menu_move_sound():
    """Play the menu navigation sound (safe no-op if unavailable)."""
    try:
        if menu_move_sound and sfx_volume > 0.0001:
            menu_move_sound.play()
    except Exception:
        pass


init_menu_move_sound()





# ---------- FUNCTIONS FOR LEADERBOARD SAVE/LOAD ----------
def load_leaderboard(filename="leaderboard.json"):
    """Load leaderboard scores from JSON file. Returns list of dictionaries with score and date."""
    if os.path.exists(filename):
        try:
            with open(filename, "r") as f:
                data = json.load(f)
                # Ensure it's a list and has valid entries
                if isinstance(data, list):
                    return data
        except Exception:
            pass
    # Return empty list if file doesn't exist or is invalid
    return []


def save_leaderboard(leaderboard, filename="leaderboard.json"):
    """Save leaderboard to JSON file."""
    try:
        with open(filename, "w") as f:
            json.dump(leaderboard, f, indent=2)
    except Exception:
        print("Warning: Could not save leaderboard.")


def add_score_to_leaderboard(score):
    """Add a new score to the leaderboard and keep top 10 unique scores."""
    from datetime import datetime
    leaderboard = load_leaderboard()

    # Add new score with timestamp
    new_entry = {
        "score": score,
        "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    leaderboard.append(new_entry)

    # Sort by score (descending)
    leaderboard.sort(key=lambda x: x["score"], reverse=True)

    # Remove duplicates (keep only highest/first occurrence of each score)
    seen_scores = set()
    unique_leaderboard = []
    for entry in leaderboard:
        if entry["score"] not in seen_scores:
            seen_scores.add(entry["score"])
            unique_leaderboard.append(entry)

    # Keep top 10 unique scores
    leaderboard = unique_leaderboard[:10]

    save_leaderboard(leaderboard)
    return leaderboard


def get_high_score():
    """Get the highest score from leaderboard."""
    leaderboard = load_leaderboard()
    if leaderboard:
        return leaderboard[0]["score"]
    return 0


# Load high score from leaderboard
high_score = get_high_score()

# Settings - base cell size
cell_size = 45  # Increased for larger game elements
food_size = 50  # Bigger food for better visibility
obstacle_size = 50  # Obstacles slightly larger than cell
powerup_size = 55  # Power-up food even larger to stand out

# Get screen info first to calculate optimal grid size
info = pygame.display.Info()
max_width = int(info.current_w * 0.99)  # Use 99% of screen width to fill screen
max_height = int(info.current_h * 0.96)  # Use 96% of screen height to fill screen
if WEB:
    max_width, max_height = 1280, 720

# Calculate grid dimensions to fill entire screen
cell_number_x = max_width // cell_size  # Number of cells that fit horizontally
cell_number_y = max_height // cell_size  # Number of cells that fit vertically

# Display settings - now based on actual screen-filling dimensions
original_width = cell_number_x * cell_size  # Calculated width
original_height = cell_number_y * cell_size  # Calculated height

# Initialize display - Start maximized for full screen coverage
# Start with maximized window for better screen filling
screen = pygame.display.set_mode((max_width, max_height), pygame.RESIZABLE)

# Calculate scaling for the larger window - should be 1.0 for exact fit
scale_x = max_width / original_width
scale_y = max_height / original_height
scale_factor = 1.0  # No scaling needed since we calculated grid to fit

scaled_width = original_width
scaled_height = original_height
offset_x = 0  # No offset needed
offset_y = 0  # No offset needed
pygame.display.set_caption("DRAGON SLITHER")
clock = pygame.time.Clock()
game_font = load_font(35)
font = load_font(20)
small_font = load_font(16)

# Load menu background (separate from game background)
menu_bg = pygame.image.load(asset_path('menu_background.jpg')).convert()
menu_bg = pygame.transform.smoothscale(menu_bg, (screen.get_width(), screen.get_height()))

# Load themes with obstacles
themes = {
    'Lava': {
        'bg': pygame.image.load(asset_path('lava2.jpg')).convert(),
        'food': pygame.image.load(asset_path('meat.png')).convert_alpha(),
        'obstacle': pygame.image.load(asset_path('lava_obstacle.png')).convert_alpha()
    },
    'Forest': {
        'bg': pygame.image.load(asset_path('Forest.jpg')).convert(),
        'food': pygame.image.load(asset_path('chicken.png')).convert_alpha(),
        'obstacle': pygame.image.load(asset_path('forest_obstacle.png')).convert_alpha()
    },
    'Ice': {
        'bg': pygame.image.load(asset_path('ice.jpg')).convert(),
        'food': pygame.image.load(asset_path('penguin.png')).convert_alpha(),
        'obstacle': pygame.image.load(asset_path('ice_obstacle.png')).convert_alpha()
    }
}

# Thumbnails for theme selection
theme_thumbnails = {
    'Forest': pygame.image.load(asset_path('Forest.jpg')).convert(),
    'Ice': pygame.image.load(asset_path('ice.jpg')).convert(),
    'Lava': pygame.image.load(asset_path('lava2.jpg')).convert()
}

# Thumbnail sizes (bigger so images are easier to see)
THEME_THUMB_SIZE = (260, 170)
DRAGON_THUMB_SIZE = (260, 170)

def _make_cover_thumbnail(img, box_size=(180, 120)):
    """Scale an image to fill box_size without stretching; center-crop overflow (no borders)."""
    box_w, box_h = int(box_size[0]), int(box_size[1])
    out = pygame.Surface((box_w, box_h))

    iw, ih = img.get_width(), img.get_height()
    if iw <= 0 or ih <= 0:
        return out

    # Cover: fill the entire box, crop extra
    scale = max(box_w / iw, box_h / ih)
    new_w = max(1, int(iw * scale))
    new_h = max(1, int(ih * scale))
    scaled = pygame.transform.smoothscale(img, (new_w, new_h))

    x = (box_w - new_w) // 2
    y = (box_h - new_h) // 2
    out.blit(scaled, (x, y))
    return out


# Scale the thumbnails (bigger, no border; keep aspect ratio via center-crop)
for theme in theme_thumbnails:
    theme_thumbnails[theme] = _make_cover_thumbnail(theme_thumbnails[theme], THEME_THUMB_SIZE)

# Thumbnails for dragon selection
dragon_thumbnails = {
    'Red Dragon': pygame.image.load(asset_path('select_red.png')).convert_alpha(),
    'Blue Dragon': pygame.image.load(asset_path('select_blue.png')).convert_alpha(),
    'Green Dragon': pygame.image.load(asset_path('select_green.png')).convert_alpha()
}

# Scale the thumbnails
for dragon in dragon_thumbnails:
    dragon_thumbnails[dragon] = pygame.transform.smoothscale(dragon_thumbnails[dragon], DRAGON_THUMB_SIZE)

selected_theme = 'Forest'
background_img = pygame.transform.smoothscale(themes[selected_theme]['bg'], (screen.get_width(), screen.get_height()))
apple = pygame.transform.scale(themes[selected_theme]['food'], (food_size, food_size))
obstacle_img = pygame.transform.scale(themes[selected_theme]['obstacle'], (obstacle_size, obstacle_size))

# Special food image (power-up)
special_food_img = pygame.image.load(asset_path('special_food.png')).convert_alpha()
special_food_img = pygame.transform.scale(special_food_img, (powerup_size, powerup_size))

difficulty_speed = 140

# Load dragons (paths)
dragons = {
    'Red Dragon': {
        'head_up': 'head_red-up.png',
        'head_down': 'head_red-down.png',
        'head_left': 'head_red-left.png',
        'head_right': 'head_red-right.png',
        'tail_up': 'tail_red-up.png',
        'tail_down': 'tail_red-down.png',
        'tail_left': 'tail_left-red.png',
        'tail_right': 'tail_red-right.png',
        'body_vertical': 'body_red-vertical.png',
        'body_horizontal': 'body_red-horizontal.png',
        'body_tr': 'body_red-tr.png',
        'body_tl': 'body_red-tl.png',
        'body_br': 'body_red-br.png',
        'body_bl': 'body_red-bl.png'
    },
    'Blue Dragon': {
        'head_up': 'head-blue_up.png',
        'head_down': 'head-blue_down.png',
        'head_left': 'head-blue_left.png',
        'head_right': 'head-blue_right.png',
        'tail_up': 'tail-blue_up.png',
        'tail_down': 'tail-blue_down.png',
        'tail_left': 'tail-blue_left.png',
        'tail_right': 'tail-blue_right.png',
        'body_vertical': 'body-blue_vertical.png',
        'body_horizontal': 'body-blue_horizontal.png',
        'body_tr': 'body-blue_tr.png',
        'body_tl': 'body-blue_tl.png',
        'body_br': 'body-blue_br.png',
        'body_bl': 'body-blue_bl.png'
    },
    'Green Dragon': {
        'head_up': 'head-up.png',
        'head_down': 'head-down.png',
        'head_left': 'head-left.png',
        'head_right': 'head-up-right.png',
        'tail_up': 'tail-up.png',
        'tail_down': 'tail-down.png',
        'tail_left': 'tail-left.png',
        'tail_right': 'tail-right.png',
        'body_vertical': 'body-vertical.png',
        'body_horizontal': 'body-horizontal.png',
        'body_tr': 'body-tr.png',
        'body_tl': 'body-tl.png',
        'body_br': 'body-br.png',
        'body_bl': 'body-bl.png'
    }
}
selected_dragon = 'Red Dragon'

SCREEN_UPDATE = pygame.USEREVENT
pygame.time.set_timer(SCREEN_UPDATE, difficulty_speed)

# Difficulty settings
difficulties = {
    'Easy': 180,  # slower
    'Medium': 140,  # normal
    'Hard': 100,  # faster
    'Extreme': 50  # super fast
}

selected_difficulty = 'Easy'
difficulty_speed = difficulties[selected_difficulty]

SCREEN_UPDATE = pygame.USEREVENT
pygame.time.set_timer(SCREEN_UPDATE, difficulty_speed)

# Menu state
game_state = 'menu'
paused = False
show_ingame_menu = False  # Track if in-game menu is visible

# Game over selection (0=Yes, 1=No)
game_over_choice_index = 0

# Menu navigation - CHANGED "Reset High Score" to "Leaderboard"
menu_options = ['Start Game', 'Difficulty', 'Options', 'Instruction', 'Leaderboard', 'Exit']
menu_selected_index = 0

# Options menu
settings_options = ['Music Volume', 'SFX Volume', 'Back']
settings_selected_index = 0
settings_dragging = None  # None | 0 (music) | 1 (sfx)
# In-game menu options
ingame_menu_options = ['Resume', 'Restart', 'Home']
ingame_menu_selected_index = 0
theme_selected_index = list(themes.keys()).index(selected_theme)  # keep in sync with current theme
dragon_selected_index = 0
fire_particles = []  # global for menu fire effect

# Countdown control (None when not counting)
countdown_start = None
countdown_seconds = 3
countdown_font = load_font(140)

# Start with menu music
play_music('menu')

# Death animation control
death_animation_start = None
death_animation_duration = 1500  # 1.5 seconds for death animation
death_particles = []
death_flash_alpha = 255


class DeathParticle:
    """Particle for death explosion effect."""

    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.vx = random.uniform(-8, 8)  # Random velocity X
        self.vy = random.uniform(-10, 2)  # Mostly upward velocity
        self.gravity = 0.3
        self.size = random.randint(5, 15)
        self.color = color
        self.alpha = 255
        self.decay = random.uniform(3, 8)  # Alpha decay rate
        self.rotation = random.uniform(0, 360)
        self.rotation_speed = random.uniform(-10, 10)

    def update(self):
        self.x += self.vx
        self.vy += self.gravity
        self.y += self.vy
        self.alpha -= self.decay
        self.rotation += self.rotation_speed
        self.size = max(1, self.size - 0.1)
        return self.alpha > 0

    def draw(self, surface):
        if self.alpha > 0:
            # Create a surface for the particle with rotation
            particle_surf = pygame.Surface((int(self.size * 2), int(self.size * 2)), pygame.SRCALPHA)
            color_with_alpha = (*self.color[:3], int(max(0, min(255, self.alpha))))
            pygame.draw.polygon(particle_surf, color_with_alpha, [
                (self.size, 0),
                (self.size * 2, self.size),
                (self.size, self.size * 2),
                (0, self.size)
            ])  # Diamond shape
            rotated = pygame.transform.rotate(particle_surf, self.rotation)
            rect = rotated.get_rect(center=(int(self.x), int(self.y)))
            surface.blit(rotated, rect)


def create_death_particles(snake_body):
    """Create explosion particles from each snake segment."""
    particles = []
    # Colors for particles (fiery explosion)
    colors = [
        (255, 100, 0),  # Orange
        (255, 50, 0),  # Red-orange
        (255, 200, 50),  # Yellow
        (255, 0, 0),  # Red
        (200, 50, 0),  # Dark red
    ]

    for segment in snake_body:
        center_x = segment.x * cell_size + cell_size // 2
        center_y = segment.y * cell_size + cell_size // 2
        # Create multiple particles per segment
        for _ in range(8):
            color = random.choice(colors)
            particles.append(DeathParticle(center_x, center_y, color))

    return particles


class _FireBreathParticle:
    def __init__(self, pos, vel, radius, life_s):
        self.pos = Vector2(pos)
        self.vel = Vector2(vel)
        self.radius = float(radius)
        self.life_s = float(life_s)
        self.max_life_s = float(life_s)
        self.seed = random.random() * 10.0
        # Flame sprite dimensions (length along travel direction)
        base = max(4.0, self.radius)
        speed = max(120.0, self.vel.length())
        self.length = base * (3.8 + min(3.0, speed / 220.0))
        self.width = base * 1.9

    def update(self, dt):
        # Flame motion + mild turbulence
        self.pos += self.vel * dt
        self.vel *= 0.94
        self.vel.y -= 25 * dt
        self.life_s -= dt
        self.radius *= 0.985
        self.length *= 0.985
        self.width *= 0.99
        return self.life_s > 0 and self.radius > 0.6

    def draw(self, surface):
        if self.life_s <= 0:
            return
        t = max(0.0, min(1.0, self.life_s / self.max_life_s))

        def lerp(a, b, x):
            return a + (b - a) * x

        def lerp3(c1, c2, x):
            return (
                int(lerp(c1[0], c2[0], x)),
                int(lerp(c1[1], c2[1], x)),
                int(lerp(c1[2], c2[2], x)),
            )

        # Flicker
        time_ms = pygame.time.get_ticks()
        time_s = time_ms / 1000.0
        flick = 0.86 + 0.14 * math.sin((time_ms / 60.0) + self.seed)
        length = max(12, int(self.length * flick))
        width = max(9, int(self.width * (0.92 + 0.14 * math.sin((time_ms / 45.0) + self.seed * 2.3))))

        # Build a tapered flame tongue (polygon) pointing RIGHT; rotated later
        spr_w = length + 10
        spr_h = width + 14
        scale = 2
        flame_hi = pygame.Surface((spr_w * scale, spr_h * scale), pygame.SRCALPHA)

        # Color ramp: hotter at start of life; slightly non-linear for smoother cooling
        heat = t ** 0.72
        outer_rgb = lerp3((60, 10, 2), (255, 120, 25), heat)
        mid_rgb = lerp3((145, 35, 0), (255, 185, 40), heat)
        core_rgb = lerp3((255, 235, 190), (255, 255, 245), heat)

        outer_a = int(145 * (t ** 1.08))
        mid_a = int(195 * (t ** 1.00))
        core_a = int(235 * (t ** 0.92))

        cy = int((spr_h * scale) // 2)
        base_x = 3 * scale

        # Wobble centerline (adds turbulence without "circle blobs")
        wob1 = math.sin(time_s * 12.0 + self.seed * 3.7)
        wob2 = math.sin(time_s * 7.0 + self.seed * 6.1)
        center_off = (wob1 * 0.7 + wob2 * 0.3) * (width * 0.18) * scale

        L = float(length * scale)
        w0 = float(width * 0.95 * scale)
        w1 = float(width * 0.55 * scale)
        w2 = float(width * 0.28 * scale)
        # Random-ish jitter that stays stable per particle (seed-based)
        j1 = math.sin(time_s * 18.0 + self.seed * 9.0) * (width * 0.07) * scale
        j2 = math.sin(time_s * 14.0 + self.seed * 11.0) * (width * 0.06) * scale
        j3 = math.sin(time_s * 20.0 + self.seed * 5.0) * (width * 0.09) * scale

        tip_y = cy + center_off + j3
        x0 = base_x
        x1 = base_x + L * 0.38
        x2 = base_x + L * 0.74
        xt = base_x + L

        outer_poly = [
            (x0, cy - w0 * 0.50 + j1),
            (x1, cy - w1 * 0.50 + center_off + j2),
            (x2, cy - w2 * 0.50 + center_off * 1.1),
            (xt, tip_y),
            (x2, cy + w2 * 0.50 + center_off * 1.1),
            (x1, cy + w1 * 0.50 + center_off + j2),
            (x0, cy + w0 * 0.50 + j1),
        ]

        mid_poly = [
            (x0 + L * 0.08, cy - w0 * 0.28 + j1 * 0.6),
            (x1 + L * 0.04, cy - w1 * 0.28 + center_off * 0.8 + j2 * 0.5),
            (x2, cy - w2 * 0.28 + center_off),
            (xt - L * 0.06, tip_y),
            (x2, cy + w2 * 0.28 + center_off),
            (x1 + L * 0.04, cy + w1 * 0.28 + center_off * 0.8 + j2 * 0.5),
            (x0 + L * 0.08, cy + w0 * 0.28 + j1 * 0.6),
        ]

        core_poly = [
            (x0 + L * 0.13, cy - w0 * 0.15 + j1 * 0.4),
            (x1 + L * 0.08, cy - w1 * 0.15 + center_off * 0.55 + j2 * 0.25),
            (x2 - L * 0.06, cy - w2 * 0.15 + center_off * 0.5),
            (xt - L * 0.18, tip_y),
            (x2 - L * 0.06, cy + w2 * 0.15 + center_off * 0.5),
            (x1 + L * 0.08, cy + w1 * 0.15 + center_off * 0.55 + j2 * 0.25),
            (x0 + L * 0.13, cy + w0 * 0.15 + j1 * 0.4),
        ]

        pygame.draw.polygon(flame_hi, (*outer_rgb, outer_a), outer_poly)
        pygame.draw.polygon(flame_hi, (*mid_rgb, mid_a), mid_poly)
        pygame.draw.polygon(flame_hi, (*core_rgb, core_a), core_poly)

        # Blue-ish base near the mouth (subtle, makes it feel hotter/realer)
        base_a = int(85 * heat)
        if base_a > 0:
            bx = int(base_x + L * 0.10)
            by = int(cy + center_off * 0.65)
            pygame.draw.ellipse(flame_hi, (90, 165, 255, base_a), pygame.Rect(bx - 6 * scale, by - 5 * scale, 12 * scale, 10 * scale))
            pygame.draw.ellipse(flame_hi, (160, 220, 255, int(base_a * 0.65)), pygame.Rect(bx - 4 * scale, by - 3 * scale, 8 * scale, 6 * scale))

        # Tiny sparks near the tip (small, not big circles)
        if t > 0.35:
            for _ in range(2):
                sx = int(base_x + L * random.uniform(0.70, 0.98))
                sy = int(cy + random.uniform(-w2 * 0.55, w2 * 0.55))
                pygame.draw.line(flame_hi, (255, 245, 220, int(160 * t)), (sx - 2, sy), (sx + 2, sy), 1)

        # Determine rotation angle from velocity
        if self.vel.length_squared() > 1e-6:
            ang = -math.degrees(math.atan2(self.vel.y, self.vel.x))
        else:
            ang = 0.0

        flame = pygame.transform.smoothscale(flame_hi, (spr_w, spr_h))
        rotated = pygame.transform.rotate(flame, ang)
        rect = rotated.get_rect(center=(int(self.pos.x), int(self.pos.y)))

        # Main flame
        surface.blit(rotated, rect)

        # Soft glow pass
        glow = pygame.transform.smoothscale(rotated, (int(rotated.get_width() * 1.12), int(rotated.get_height() * 1.12)))
        glow_rect = glow.get_rect(center=rect.center)
        surface.blit(glow, glow_rect, special_flags=pygame.BLEND_RGBA_ADD)


class _SmokePuffParticle:
    def __init__(self, pos, vel, radius, life_s):
        self.pos = Vector2(pos)
        self.vel = Vector2(vel)
        self.radius = float(radius)
        self.life_s = float(life_s)
        self.max_life_s = float(life_s)
        self.seed = random.random() * 10.0

    def update(self, dt):
        # drift upward, expand, and fade
        self.pos += self.vel * dt
        self.vel *= 0.98
        self.vel.y -= 14 * dt
        self.life_s -= dt
        self.radius *= 1.008
        return self.life_s > 0 and self.radius < 90

    def draw(self, surface):
        if self.life_s <= 0:
            return
        t = max(0.0, min(1.0, self.life_s / self.max_life_s))
        time = pygame.time.get_ticks() / 1000.0
        wobble = math.sin(time * 2.0 + self.seed) * 0.08
        r = int(max(3, self.radius * (1.0 + wobble)))
        a = int(62 * (t ** 1.8))
        base = 80 + int(30 * t)
        color = (base, base, base, a)

        # Less "perfect circle": draw a small cluster of offset ellipses, then rotate
        w = int(r * 2.6)
        h = int(r * 1.8)
        puff = pygame.Surface((w + 2, h + 2), pygame.SRCALPHA)
        cx = (w + 2) // 2
        cy = (h + 2) // 2
        pygame.draw.ellipse(puff, color, pygame.Rect(cx - int(w * 0.32), cy - int(h * 0.30), int(w * 0.52), int(h * 0.50)))
        pygame.draw.ellipse(puff, color, pygame.Rect(cx - int(w * 0.12), cy - int(h * 0.38), int(w * 0.42), int(h * 0.55)))
        pygame.draw.ellipse(puff, (base, base, base, int(a * 0.75)), pygame.Rect(cx - int(w * 0.42), cy - int(h * 0.18), int(w * 0.45), int(h * 0.42)))

        ang = 0.0
        if self.vel.length_squared() > 1e-6:
            ang = -math.degrees(math.atan2(self.vel.y, self.vel.x))
        rot = pygame.transform.rotate(puff, ang)
        rect = rot.get_rect(center=(int(self.pos.x), int(self.pos.y)))
        surface.blit(rot, rect)


def draw_death_animation(start_time, snake_body, score):
    """Draw the death animation with particles and flash effect."""
    global death_particles, death_flash_alpha

    elapsed = pygame.time.get_ticks() - start_time
    progress = min(1.0, elapsed / death_animation_duration)

    # Draw background
    screen.blit(background_img, (0, 0))

    # Draw food and obstacles (static elements)
    if hasattr(main_game, 'fruit'):
        main_game.fruit.draw_fruit()
    if hasattr(main_game, 'obstacles') and main_game.obstacles:
        main_game.obstacles.draw_obstacles()

    # Update and draw particles
    death_particles = [p for p in death_particles if p.update()]
    for particle in death_particles:
        particle.draw(screen)

    # Draw fading snake if early in animation
    if progress < 0.3:
        # Create a fading effect for the snake
        fade_alpha = int(255 * (1 - progress / 0.3))
        snake_surface = pygame.Surface((screen.get_width(), screen.get_height()), pygame.SRCALPHA)
        # Draw snake body on temporary surface
        for index, block in enumerate(snake_body):
            x_pos = int(block.x * cell_size)
            y_pos = int(block.y * cell_size)
            block_rect = pygame.Rect(x_pos, y_pos, cell_size, cell_size)
            if index == 0:
                head_rect = main_game.snake.head.get_rect(center=block_rect.center)
                temp_head = main_game.snake.head.copy()
                temp_head.set_alpha(fade_alpha)
                snake_surface.blit(temp_head, head_rect)
            elif index == len(snake_body) - 1:
                tail_rect = main_game.snake.tail.get_rect(center=block_rect.center)
                temp_tail = main_game.snake.tail.copy()
                temp_tail.set_alpha(fade_alpha)
                snake_surface.blit(temp_tail, tail_rect)
            else:
                # Body segments - draw as simple colored rect that fades
                color_with_alpha = (139, 69, 19, fade_alpha)  # Brown with alpha
                pygame.draw.rect(snake_surface, color_with_alpha, block_rect)
        screen.blit(snake_surface, (0, 0))

    # Red flash effect at the start
    if progress < 0.15:
        flash_progress = progress / 0.15
        flash_alpha = int(150 * (1 - flash_progress))
        flash_surface = pygame.Surface((screen.get_width(), screen.get_height()), pygame.SRCALPHA)
        flash_surface.fill((255, 0, 0, flash_alpha))
        screen.blit(flash_surface, (0, 0))

    # Draw "GAME OVER" text fading in
    if progress > 0.4:
        text_alpha = int(255 * min(1.0, (progress - 0.4) / 0.3))
        title_font = load_font(70)
        game_over_text = render_text_with_outline("GAME OVER", title_font, (255, 0, 0), (0, 0, 0), 4)
        game_over_text.set_alpha(text_alpha)
        text_rect = game_over_text.get_rect(center=(screen.get_width() // 2, screen.get_height() // 2 - 50))
        screen.blit(game_over_text, text_rect)

        # Score text
        score_text = render_text_with_outline(f"Score: {score}", game_font, (255, 255, 255), (0, 0, 0), 3)
        score_text.set_alpha(text_alpha)
        score_rect = score_text.get_rect(center=(screen.get_width() // 2, screen.get_height() // 2 + 30))
        screen.blit(score_text, score_rect)

    pygame.display.update()
    return elapsed >= death_animation_duration


# -------------------- CLASSES --------------------
class SNAKE:
    def __init__(self, dragon_name):
        self.body = [Vector2(5, 10), Vector2(4, 10), Vector2(3, 10)]
        self.direction = Vector2(1, 0)
        self.new_block = False
        self.powered_up = False  # Track if snake has power-up
        self.wall_pass = False  # Allows going through walls temporarily
        self.power_up_time = 0  # Track when power-up was acquired
        dragon = dragons[dragon_name]

        def load_scaled_image(filename, size=(cell_size, cell_size)):
            image = pygame.image.load(asset_path(filename)).convert_alpha()
            return pygame.transform.smoothscale(image, size)

        def load_scaled_head(filename):
            head_width = int(cell_size * 1.5)  # Larger dragon head
            head_height = int(cell_size * 1.5)
            image = pygame.image.load(asset_path(filename)).convert_alpha()
            return pygame.transform.smoothscale(image, (head_width, head_height))

        def load_scaled_tail(filename):
            tail_width = int(cell_size * 1.2)  # Slightly larger tail
            tail_height = int(cell_size * 1.2)
            image = pygame.image.load(asset_path(filename)).convert_alpha()
            return pygame.transform.smoothscale(image, (tail_width, tail_height))

        self.head_up = load_scaled_head(dragon['head_up'])
        self.head_down = load_scaled_head(dragon['head_down'])
        self.head_right = load_scaled_head(dragon['head_right'])
        self.head_left = load_scaled_head(dragon['head_left'])

        self.tail_up = load_scaled_tail(dragon['tail_up'])
        self.tail_down = load_scaled_tail(dragon['tail_down'])
        self.tail_right = load_scaled_tail(dragon['tail_right'])
        self.tail_left = load_scaled_tail(dragon['tail_left'])

        self.body_vertical = load_scaled_image(dragon['body_vertical'])
        self.body_horizontal = load_scaled_image(dragon['body_horizontal'])
        self.body_tr = load_scaled_image(dragon['body_tr'])
        self.body_tl = load_scaled_image(dragon['body_tl'])
        self.body_br = load_scaled_image(dragon['body_br'])
        self.body_bl = load_scaled_image(dragon['body_bl'])

        self.crunch_sound = pygame.mixer.Sound(asset_path('Sound_crunch' + SND))
        try:
            self.crunch_sound.set_volume(sfx_volume)
        except Exception:
            pass

        # Fire breath VFX (during power-up)
        self._fire_particles = []
        self._smoke_particles = []
        self._fire_last_ms = None
        self._fire_spawn_accum = 0.0
        self._fire_burst_until_ms = 0
        self._last_mouth_px = None
        self._last_fire_intensity = 0.0
        self._fire_sfx_last_ms = 0

    def on_powerup_start(self):
        now = pygame.time.get_ticks()
        # Small burst right when power-up starts
        self._fire_burst_until_ms = now + 700
        self._fire_spawn_accum = 0.0

        # Fire SFX (one-shot whoosh)
        global fire_breath_sound
        try:
            if fire_breath_sound and (now - self._fire_sfx_last_ms) > 250:
                fire_breath_sound.set_volume(sfx_volume)
                fire_breath_sound.play()
                self._fire_sfx_last_ms = now
        except Exception:
            pass

    def on_powerup_end(self):
        # Clear particles so visuals stop immediately
        self._fire_particles = []
        self._smoke_particles = []
        self._fire_spawn_accum = 0.0

    def _fire_dt(self):
        now = pygame.time.get_ticks()
        if self._fire_last_ms is None:
            self._fire_last_ms = now
            return 0.0, now
        dt = (now - self._fire_last_ms) / 1000.0
        self._fire_last_ms = now
        return max(0.0, min(0.05, dt)), now

    def _head_center_px(self):
        head = self.body[0]
        x_pos = int(head.x * cell_size)
        y_pos = int(head.y * cell_size)
        rect = pygame.Rect(x_pos, y_pos, cell_size, cell_size)
        return Vector2(rect.center)

    def _facing_dir(self):
        d = Vector2(self.direction)
        if d.length_squared() > 0:
            try:
                return d.normalize()
            except Exception:
                return d
        # Fallback from body relation
        if len(self.body) >= 2:
            rel = self.body[0] - self.body[1]
            if rel.length_squared() > 0:
                try:
                    return rel.normalize()
                except Exception:
                    return rel
        return Vector2(1, 0)

    def _mouth_pos_px(self):
        center = self._head_center_px()
        dirn = self._facing_dir()
        # Slightly forward from the head center
        return center + dirn * (cell_size * 0.55)

    def _spawn_fire(self, dt, now_ms):
        if not self.powered_up:
            return

        mouth = self._mouth_pos_px()
        self._last_mouth_px = Vector2(mouth)
        dirn = self._facing_dir()
        perp = Vector2(-dirn.y, dirn.x)

        burst = now_ms < self._fire_burst_until_ms
        rate = 160.0 if burst else 55.0  # particles/sec
        self._last_fire_intensity = 1.0 if burst else 0.65

        self._fire_spawn_accum += rate * dt
        spawn_n = int(self._fire_spawn_accum)
        if spawn_n <= 0:
            return
        self._fire_spawn_accum -= spawn_n

        for _ in range(min(spawn_n, 12)):
            speed = random.uniform(320, 560) * (1.15 if burst else 1.0)
            spread = random.uniform(-150, 150)
            lift = random.uniform(-80, -20)
            vel = dirn * speed + perp * spread + Vector2(0, lift)
            radius = random.uniform(5.0, 10.0) * (1.1 if burst else 1.0)
            life = random.uniform(0.18, 0.32)
            p = _FireBreathParticle(mouth, vel, radius, life)
            self._fire_particles.append(p)

            # a little smoke behind flame (reduced to avoid obvious "circles")
            if random.random() < (0.35 if burst else 0.22):
                sm_vel = dirn * random.uniform(40, 90) + perp * random.uniform(-25, 25) + Vector2(0, random.uniform(-40, -10))
                sm_pos = mouth - dirn * random.uniform(6, 18)
                sm_rad = random.uniform(6, 12)
                sm_life = random.uniform(0.45, 0.80)
                self._smoke_particles.append(_SmokePuffParticle(sm_pos, sm_vel, sm_rad, sm_life))

        # Hard cap
        if len(self._fire_particles) > 220:
            self._fire_particles = self._fire_particles[-220:]
        if len(self._smoke_particles) > 180:
            self._smoke_particles = self._smoke_particles[-180:]

    def _update_and_draw_fire(self):
        dt, now_ms = self._fire_dt()

        # Update particles
        if dt > 0:
            alive_smoke = []
            for p in self._smoke_particles:
                if p.update(dt):
                    alive_smoke.append(p)
            self._smoke_particles = alive_smoke

            alive = []
            for p in self._fire_particles:
                if p.update(dt):
                    alive.append(p)
            self._fire_particles = alive

        # Spawn after updating so the head feels responsive
        self._spawn_fire(dt, now_ms)

        # Draw (smoke behind fire)
        for p in self._smoke_particles:
            p.draw(screen)
        for p in self._fire_particles:
            p.draw(screen)

    def draw_snake(self):
        self.update_head_graphics()
        self.update_tail_graphics()
        head_rect = None
        head_sprite = None
        for index, block in enumerate(self.body):
            x_pos = int(block.x * cell_size)
            y_pos = int(block.y * cell_size)
            block_rect = pygame.Rect(x_pos, y_pos, cell_size, cell_size)

            # No appearance change during power-up (we keep appearance consistent)
            if index == 0:
                head_rect = self.head.get_rect(center=block_rect.center)
                head_sprite = self.head
            elif index == len(self.body) - 1:
                tail_rect = self.tail.get_rect(center=block_rect.center)
                screen.blit(self.tail, tail_rect)
            else:
                prev_block = self.body[index + 1] - block
                next_block = self.body[index - 1] - block
                if prev_block.x == next_block.x:
                    screen.blit(self.body_vertical, block_rect)
                elif prev_block.y == next_block.y:
                    screen.blit(self.body_horizontal, block_rect)
                else:
                    if (prev_block.x == -1 and next_block.y == -1) or (prev_block.y == -1 and next_block.x == -1):
                        screen.blit(self.body_tl, block_rect)
                    elif (prev_block.x == -1 and next_block.y == 1) or (prev_block.y == 1 and next_block.x == -1):
                        screen.blit(self.body_bl, block_rect)
                    elif (prev_block.x == 1 and next_block.y == -1) or (prev_block.y == -1 and next_block.x == 1):
                        screen.blit(self.body_tr, block_rect)
                    elif (prev_block.x == 1 and next_block.y == 1) or (prev_block.y == 1 and next_block.x == 1):
                        screen.blit(self.body_br, block_rect)

        # Draw fire first, then draw the head on top so flames never cover it.
        if self.powered_up:
            self._update_and_draw_fire()
        if head_sprite is not None and head_rect is not None:
            screen.blit(head_sprite, head_rect)

    def update_head_graphics(self):
        # Determine direction by looking at second segment relative to head
        head_relation = self.body[1] - self.body[0]
        if head_relation == Vector2(1, 0):
            self.head = self.head_left
        elif head_relation == Vector2(-1, 0):
            self.head = self.head_right
        elif head_relation == Vector2(0, 1):
            self.head = self.head_up
        elif head_relation == Vector2(0, -1):
            self.head = self.head_down

    def update_tail_graphics(self):
        tail_relation = self.body[-2] - self.body[-1]
        if tail_relation == Vector2(1, 0):
            self.tail = self.tail_left
        elif tail_relation == Vector2(-1, 0):
            self.tail = self.tail_right
        elif tail_relation == Vector2(0, 1):
            self.tail = self.tail_up
        elif tail_relation == Vector2(0, -1):
            self.tail = self.tail_down

    def move_snake(self):
        if self.new_block:
            self.body.insert(0, self.body[0] + self.direction)
            self.new_block = False
        else:
            self.body = [self.body[0] + self.direction] + self.body[:-1]

    def add_block(self):
        self.new_block = True

    def play_crunch_sound(self):
        try:
            try:
                self.crunch_sound.set_volume(sfx_volume)
            except Exception:
                pass
            self.crunch_sound.play()
        except Exception:
            pass




class FRUIT:
    def __init__(self, is_special=False):
        self.pos = Vector2(0, 0)
        self.is_special = is_special
        self.randomize([])

    def draw_fruit(self):
        # Add jumping animation using sine wave
        jump_offset = math.sin(pygame.time.get_ticks() / 200) * 8  # 8 pixels jump height

        x = int(self.pos.x * cell_size + (cell_size - food_size) / 5)
        y = int(self.pos.y * cell_size + (cell_size - food_size) / 5 + jump_offset)
        fruit_rect = pygame.Rect(x, y, food_size, food_size)
        if self.is_special:
            screen.blit(special_food_img, fruit_rect)
        else:
            screen.blit(apple, fruit_rect)

    def randomize(self, avoid_positions):
        while True:
            new_pos = Vector2(random.randint(0, cell_number_x - 1), random.randint(0, cell_number_y - 1))
            if new_pos not in avoid_positions:
                self.pos = new_pos
                break


class OBSTACLE:
    def __init__(self, count=5, image=None):
        self.positions = []
        self.image = pygame.transform.scale(image, (obstacle_size, obstacle_size)) if image else None
        self.randomize(count, [])

    def draw_obstacles(self):
        for pos in self.positions:
            obstacle_rect = pygame.Rect(int(pos.x * cell_size), int(pos.y * cell_size), cell_size, cell_size)
            if self.image:
                screen.blit(self.image, obstacle_rect)
            else:
                pygame.draw.rect(screen, (150, 75, 0), obstacle_rect)

    def randomize(self, count, avoid_positions):
        """Place `count` obstacles avoiding positions in avoid_positions."""
        self.positions = []
        attempts = 0
        max_attempts = count * 500  # safety to prevent infinite loops
        while len(self.positions) < count and attempts < max_attempts:
            new_pos = Vector2(random.randint(0, cell_number_x - 1), random.randint(0, cell_number_y - 1))
            if new_pos not in avoid_positions and new_pos not in self.positions:
                self.positions.append(new_pos)
            attempts += 1
        # If we failed to place enough due to crowded board, just keep what we have.


class MAIN:
    def __init__(self):
        global obstacle_img
        self.snake = SNAKE(selected_dragon)
        self.score = 0
        self.countdown_start = None
        self.fruit = FRUIT(is_special=False)
        self.fruit.randomize(self.snake.body)
        self.fruit2 = FRUIT(is_special=True)
        self.show_special = False  # Track if power-up fruit should appear
        self.obstacles = OBSTACLE(count=random.randint(10, 20), image=obstacle_img)
        avoid_initial = self.snake.body + [self.fruit.pos]
        self.obstacles.randomize(len(self.obstacles.positions), avoid_initial)
        self.running = True
        self.power_up_duration = 5000  # milliseconds
        # 🔥 Auto-enable power-up for Extreme difficulty
        # 🔥 Extreme Mode: Permanent god mode
        if selected_difficulty == "Extreme":
            self.snake.powered_up = True
            self.snake.wall_pass = True
            self.snake.power_up_time = 0  # no timer
            self.permanent_extreme = True
            try:
                self.snake.on_powerup_start()
            except Exception:
                pass
        else:
            self.permanent_extreme = False

    def update(self):
        if not paused:
            self.snake.move_snake()

            # Handle power-up expiration and reset obstacles
            # Handle power-up expiration (skip in Extreme mode)
            if not getattr(self, "permanent_extreme", False):
                if self.snake.powered_up and pygame.time.get_ticks() - self.snake.power_up_time > self.power_up_duration:
                    try:
                        self.snake.on_powerup_end()
                    except Exception:
                        pass
                    self.snake.powered_up = False
                    self.snake.wall_pass = False
                    avoid_positions = self.snake.body + [self.fruit.pos]
                    self.obstacles.randomize(random.randint(10, 20), avoid_positions)

            self.check_collision()
            self.check_fail()

            # If all obstacles are gone, move obstacles to a new random area
            if len(self.obstacles.positions) == 0:
                avoid_positions = self.snake.body + [self.fruit.pos, self.fruit2.pos]
                new_count = random.randint(10, 20)  # randomize new number of obstacles
                self.obstacles.randomize(new_count, avoid_positions)

            # Show power-up food when score is 3 or every 3 after that
            if self.score != 0 and self.score % 3 == 0 and not self.show_special:
                self.show_special = True
                self.fruit2.randomize(self.snake.body + self.obstacles.positions + [self.fruit.pos])
            elif self.score % 3 != 0:
                self.show_special = False

    def draw_elements(self):
        # Use scaled surface approach when window is not original size
        if scale_factor != 1.0:
            # Fill entire screen with background first
            screen.blit(background_img, (0, 0))

            game_surface = pygame.Surface((original_width, original_height))

            # Create properly sized background for game surface
            game_bg = pygame.transform.smoothscale(themes[selected_theme]['bg'], (original_width, original_height))
            game_surface.blit(game_bg, (0, 0))

            # Temporarily redirect drawing to game surface
            old_screen = globals()['screen']
            globals()['screen'] = game_surface

            self.fruit.draw_fruit()
            if self.show_special:
                self.fruit2.draw_fruit()
            self.obstacles.draw_obstacles()
            self.snake.draw_snake()
            self.draw_score()

            # Draw menu icon in top-left corner
            self.draw_menu_icon()

            # Show power-up only if not in permanent Extreme mode
            if self.snake.powered_up and not getattr(self, "permanent_extreme", False):
                time_left = max(0,
                                (self.power_up_duration - (pygame.time.get_ticks() - self.snake.power_up_time)) // 1000)
                power_text = render_text_with_outline(f"POWER-UP: {time_left}s", game_font, (255, 255, 0), (255, 0, 0),
                                                      2)
                power_rect = power_text.get_rect(topleft=(20, 60))  # Moved down to avoid overlap with menu icon
                game_surface.blit(power_text, power_rect)

            elif getattr(self, "permanent_extreme", False):
                god_text = render_text_with_outline("EXTREME MODE: GOD POWER", font, (255, 255, 0), (255, 0, 0), 2)
                god_rect = god_text.get_rect(topleft=(20, 60))  # Moved down to avoid overlap with menu icon
                game_surface.blit(god_text, god_rect)

            # Restore screen and scale the game surface
            globals()['screen'] = old_screen
            scaled_surface = pygame.transform.scale(game_surface, (int(original_width * scale_factor),
                                                                   int(original_height * scale_factor)))
            screen.blit(scaled_surface, (offset_x, offset_y))
        else:
            screen.blit(background_img, (0, 0))
            self.fruit.draw_fruit()
            if self.show_special:
                self.fruit2.draw_fruit()
            self.obstacles.draw_obstacles()
            self.snake.draw_snake()
            self.draw_score()

            # Draw menu icon in top-left corner
            self.draw_menu_icon()

            # Show power-up only if not in permanent Extreme mode
            if self.snake.powered_up and not getattr(self, "permanent_extreme", False):
                time_left = max(0,
                                (self.power_up_duration - (pygame.time.get_ticks() - self.snake.power_up_time)) // 1000)
                power_text = render_text_with_outline(f"POWER-UP: {time_left}s", game_font, (255, 255, 0), (255, 0, 0),
                                                      2)
                power_rect = power_text.get_rect(topleft=(20, 60))  # Moved down to avoid overlap with menu icon
                screen.blit(power_text, power_rect)

            elif getattr(self, "permanent_extreme", False):
                god_text = render_text_with_outline("EXTREME MODE: GOD POWER", font, (255, 255, 0), (255, 0, 0), 2)
                god_rect = god_text.get_rect(topleft=(20, 60))  # Moved down to avoid overlap with menu icon
                screen.blit(god_text, god_rect)

    def check_collision(self):
        # Normal food
        if self.snake.body[0] == self.fruit.pos:
            self.snake.add_block()
            self.snake.play_crunch_sound()
            self.score += 1
            self.fruit.randomize(self.snake.body + self.obstacles.positions)

        # Special food (only active when visible)
        if self.show_special and self.snake.body[0] == self.fruit2.pos:
            self.snake.add_block()
            self.snake.play_crunch_sound()
            self.score += 2
            self.snake.powered_up = True
            self.snake.wall_pass = True
            self.snake.power_up_time = pygame.time.get_ticks()
            try:
                self.snake.on_powerup_start()
            except Exception:
                pass
            self.show_special = False
            # Do NOT move obstacles
            self.fruit2.randomize(self.snake.body + self.obstacles.positions + [self.fruit.pos])

            # Optionally: when power-up collected, you may also want to reset obstacles immediately
            # (uncomment next two lines if you want immediate obstacle shuffle on pickup)
            # avoid_positions = self.snake.body + [self.fruit.pos, self.fruit2.pos]
            # self.obstacles.randomize(len(self.obstacles.positions), avoid_positions)

    def check_fail(self):
        # check wall collision
        # Wall collision or wrap-around if wall_pass active
        if self.snake.wall_pass:
            head = self.snake.body[0]
            if head.x >= cell_number_x:
                head.x = 0
            elif head.x < 0:
                head.x = cell_number_x - 1
            if head.y >= cell_number_y:
                head.y = 0
            elif head.y < 0:
                head.y = cell_number_y - 1
            self.snake.body[0] = head
        else:
            if not 0 <= self.snake.body[0].x < cell_number_x or not 0 <= self.snake.body[0].y < cell_number_y:
                self.running = False

        # check self collision
        for block in self.snake.body[1:]:
            if block == self.snake.body[0]:
                self.running = False

        # check obstacle collision
        # check obstacle collision
        if self.snake.body[0] in self.obstacles.positions:
            # Extreme mode or powered up: eat obstacle (but do not move them)
            if getattr(self, "permanent_extreme", False) or self.snake.powered_up:
                self.score += 1
                self.snake.play_crunch_sound()
                # Remove that obstacle only (do not randomize new ones)
                self.obstacles.positions.remove(self.snake.body[0])
            else:
                self.running = False

    def draw_score(self):
        # Draw current score at the top-right
        score_surface = render_text_with_outline(f"Score: {self.score}", font, (255, 255, 255), (0, 0, 0), 2)
        score_rect = score_surface.get_rect(topright=(original_width - 20, 20))
        screen.blit(score_surface, score_rect)

    def draw_menu_icon(self):
        """Draw hamburger menu icon in top-left corner"""
        icon_size = 40
        icon_x = 20
        icon_y = 20

        # Draw background circle
        pygame.draw.circle(screen, (0, 0, 0, 120), (icon_x + icon_size // 2, icon_y + icon_size // 2),
                           icon_size // 2 + 2)
        pygame.draw.circle(screen, (255, 165, 0), (icon_x + icon_size // 2, icon_y + icon_size // 2), icon_size // 2)

        # Draw three horizontal lines (hamburger icon)
        line_width = icon_size - 16
        line_height = 3
        line_x = icon_x + 8

        for i in range(3):
            line_y = icon_y + 10 + (i * 8)
            pygame.draw.rect(screen, (255, 255, 255), (line_x, line_y, line_width, line_height))

    def get_menu_icon_rect(self):
        """Return the clickable area for the menu icon"""
        return pygame.Rect(20, 20, 40, 40)


# -------------------- FUNCTIONS --------------------
def handle_window_resize(new_width, new_height):
    global scale_factor, offset_x, offset_y, menu_bg, background_img
    global cell_number_x, cell_number_y, original_width, original_height

    # Recalculate grid dimensions to fill entire window
    cell_number_x = new_width // cell_size  # Number of cells that fit horizontally
    cell_number_y = new_height // cell_size  # Number of cells that fit vertically

    # Update original dimensions to match new grid
    original_width = cell_number_x * cell_size
    original_height = cell_number_y * cell_size

    # No scaling needed - grid fills entire window
    scale_factor = 1.0
    offset_x = 0
    offset_y = 0

    # Scale backgrounds to fill entire window (smooth scaling for better quality)
    menu_bg = pygame.image.load(asset_path('menu_background.jpg')).convert()
    menu_bg = pygame.transform.smoothscale(menu_bg, (new_width, new_height))
    background_img = pygame.transform.smoothscale(themes[selected_theme]['bg'], (new_width, new_height))


def render_text_with_outline(text, font, text_color, outline_color, outline_width=2):
    base = font.render(text, True, text_color)
    size = (base.get_width() + 2 * outline_width, base.get_height() + 2 * outline_width)
    img = pygame.Surface(size, pygame.SRCALPHA)
    for dx in range(-outline_width, outline_width + 1):
        for dy in range(-outline_width, outline_width + 1):
            if dx != 0 or dy != 0:
                img.blit(font.render(text, True, outline_color), (dx + outline_width, dy + outline_width))
    img.blit(base, (outline_width, outline_width))
    return img


class _MenuEmberParticle:
    def __init__(self, pos, vel, radius, color, life_s):
        self.pos = Vector2(pos)
        self.vel = Vector2(vel)
        self.radius = float(radius)
        self.color = color
        self.life_s = float(life_s)
        self.max_life_s = float(life_s)

    def update(self, dt):
        self.vel.y += 60 * dt
        self.pos += self.vel * dt
        self.life_s -= dt
        self.radius *= 0.99
        return self.life_s > 0 and self.radius > 0.4

    def draw(self, surface):
        if self.life_s <= 0:
            return
        alpha = int(220 * max(0.0, min(1.0, self.life_s / self.max_life_s)))
        color = (self.color[0], self.color[1], self.color[2], alpha)
        pygame.draw.circle(surface, color, (int(self.pos.x), int(self.pos.y)), int(self.radius))


class MenuDragonEffect:
    """Lightweight animated snake-dragon + ember trail for the main menu."""

    def __init__(self, width, height, dragon_name_override=None):
        self.bounds_w = int(width)
        self.bounds_h = int(height)
        self.t = 0.0
        self.x = -140.0
        self.y_base = max(90, min(int(height * 0.35), int(height) - 120))
        self.speed = 170.0
        self.last_ms = None
        self.particles = []

        self.dragon_name_override = dragon_name_override

        # Movement direction (default matches old behavior: to the right)
        self.move_dir = Vector2(1, 0)

        # Serpentine body settings (snake-dragon)
        self.segment_count = 26
        self.segment_spacing = 18
        self.body_amp = 26
        self.body_freq = 0.55

        self._head_pos = Vector2(self.x, self.y_base)
        self._mouth_pos = Vector2(self.x + 14, self.y_base)
        self._tail_pos = Vector2(self.x - self.segment_count * self.segment_spacing, self.y_base)

        # Use the currently selected dragon (no automatic color cycling)

        # Optional: external realistic image (drop one of these into the folder)
        self._external_image = None
        self._external_image_name = None
        self._load_external_realistic_image()

        # Sprite-based snake-dragon (uses existing game assets if present)
        self._sprite_head = None
        self._sprite_body = None
        self._sprite_tail = None
        self._sprite_key = None
        self._rot_cache = {}

        # Scale for sprite-based menu dragon
        self._sprite_scale = 2.2


    def _candidate_asset_roots(self):
        roots = []
        try:
            roots.append(os.getcwd())
        except Exception:
            pass
        try:
            roots.append(os.path.dirname(os.path.abspath(__file__)))
        except Exception:
            pass
        # Subfolders the sprites live in (img/ holds the dragon head/body/tail images)
        for base in list(roots):
            roots.append(os.path.join(base, 'img'))
            roots.append(os.path.join(base, 'APPLICATION'))
        # Deduplicate while preserving order
        uniq = []
        for r in roots:
            if r and r not in uniq:
                uniq.append(r)
        return uniq


    def _load_image_anywhere(self, filename, alpha=True):
        for root in self._candidate_asset_roots():
            path = os.path.join(root, filename)
            try:
                if os.path.exists(path):
                    img = pygame.image.load(path)
                    return img.convert_alpha() if alpha else img.convert()
            except Exception:
                continue
        return None


    def _load_external_realistic_image(self):
        candidates = [
            'realistic_dragon.png',
            'realistic_dragon.webp',
            'realistic_dragon.jpg',
            'dragon_realistic.png',
            'menu_dragon.png',
            'dragon.png',
        ]
        for name in candidates:
            img = self._load_image_anywhere(name, alpha=True)
            if img is not None:
                self._external_image = img
                self._external_image_name = name
                break


    def _ensure_sprite_assets(self):
        # Re-load if selected dragon changes
        if self.dragon_name_override:
            dragon_name = self.dragon_name_override
        else:
            try:
                dragon_name = selected_dragon
            except Exception:
                dragon_name = None
        if dragon_name is None:
            return False
        if self._sprite_key == dragon_name and self._sprite_head is not None and self._sprite_body is not None:
            return True

        mapping = None
        try:
            mapping = dragons.get(dragon_name)
        except Exception:
            mapping = None
        if not mapping:
            return False

        head_file = mapping.get('head_right') or mapping.get('head_up')
        body_file = mapping.get('body_horizontal') or mapping.get('body_vertical')
        tail_file = mapping.get('tail_right') or mapping.get('tail_up')
        if not head_file or not body_file or not tail_file:
            return False

        head = self._load_image_anywhere(head_file, alpha=True)
        body = self._load_image_anywhere(body_file, alpha=True)
        tail = self._load_image_anywhere(tail_file, alpha=True)
        if head is None or body is None or tail is None:
            return False

        # Scale up for the menu
        def _scale(img):
            w = max(1, int(img.get_width() * self._sprite_scale))
            h = max(1, int(img.get_height() * self._sprite_scale))
            # Smoothscale looks better for larger UI sizes
            return pygame.transform.smoothscale(img, (w, h))

        self._sprite_head = _scale(head)
        self._sprite_body = _scale(body)
        self._sprite_tail = _scale(tail)
        self._sprite_key = dragon_name
        self._rot_cache.clear()
        return True

    def _dt(self):
        now = pygame.time.get_ticks()
        if self.last_ms is None:
            self.last_ms = now
            return 0.0
        dt = (now - self.last_ms) / 1000.0
        self.last_ms = now
        return max(0.0, min(0.05, dt))

    def _rot(self, v, deg):
        rad = math.radians(deg)
        c = math.cos(rad)
        s = math.sin(rad)
        return Vector2(v.x * c - v.y * s, v.x * s + v.y * c)

    def _spawn_ember(self, world_pos, intensity=1.0):
        # Colors stick to existing fiery palette used elsewhere
        base_colors = [(255, 160, 40), (255, 120, 20), (255, 200, 60)]
        color = random.choice(base_colors)
        vel = Vector2(random.uniform(-50, -10), random.uniform(-20, 35)) * intensity
        radius = random.uniform(1.8, 3.8) * intensity
        life = random.uniform(0.35, 0.75)
        self.particles.append(_MenuEmberParticle(world_pos, vel, radius, color, life))
        if len(self.particles) > 180:
            self.particles = self.particles[-180:]

    def update(self):
        dt = self._dt()
        self.t += dt

        # Move across top portion of the screen
        self.x += self.speed * dt
        wave = math.sin(self.t * 1.15) * 22
        y = self.y_base + wave

        # Wrap only after the tail fully exits the right side
        # (prevents the dragon from "disappearing" while the body is still visible)
        tail_clear_x = self.x - (self.segment_count - 1) * self.segment_spacing
        if tail_clear_x > self.bounds_w + 220:
            self.x = -160.0
            self.y_base = random.randint(max(90, int(self.bounds_h * 0.22)), max(100, int(self.bounds_h * 0.45)))

        # Update particles
        if dt > 0:
            self.particles = [p for p in self.particles if p.update(dt)]

        # Cache head/mouth/tail positions for ember spawns
        self._head_pos = Vector2(self.x, y)
        forward = Vector2(self.move_dir)
        if forward.length_squared() == 0:
            forward = Vector2(1, 0)
        else:
            forward = forward.normalize()
        self._mouth_pos = self._head_pos + forward * 18

        # Tail is last segment on the body curve
        tail_dir = Vector2(self.move_dir)
        if tail_dir.length_squared() == 0:
            tail_dir = Vector2(1, 0)
        else:
            tail_dir = tail_dir.normalize()
        tail_perp = Vector2(-tail_dir.y, tail_dir.x)
        tail_back = self._head_pos - tail_dir * ((self.segment_count - 1) * self.segment_spacing)
        tail_phase = (self.t * 2 * math.pi * self.body_freq) + (self.segment_count - 1) * 0.35
        tail_offset = math.sin(tail_phase) * (self.body_amp * 0.25)
        self._tail_pos = tail_back + tail_perp * tail_offset

        if random.random() < 0.32:
            self._spawn_ember(self._tail_pos, intensity=1.0)
        if random.random() < 0.07:
            self._spawn_ember(self._mouth_pos, intensity=1.5)

    def update_state(self, dt, t, head_x, y_base):
        """Update using shared convoy state (no internal motion/wrap)."""
        dt = max(0.0, min(0.05, float(dt)))
        self.t = float(t)
        # This method is kept for backward compatibility but now delegates to the vector form
        self.update_state_vec(dt, t, Vector2(float(head_x), float(y_base)), Vector2(1, 0))

    def update_state_vec(self, dt, t, head_pos, move_dir):
        """Update using shared convoy state with an explicit direction and head position."""
        dt = max(0.0, min(0.05, float(dt)))
        self.t = float(t)
        self.move_dir = Vector2(move_dir)
        if self.move_dir.length_squared() == 0:
            self.move_dir = Vector2(1, 0)
        else:
            self.move_dir = self.move_dir.normalize()

        head_pos = Vector2(head_pos)
        self.x = float(head_pos.x)
        self.y_base = float(head_pos.y)

        # For vertical/horizontal movement, apply a small sideways wave (perpendicular to motion)
        perp = Vector2(-self.move_dir.y, self.move_dir.x)
        wave = math.sin(self.t * 1.15) * 22
        head = head_pos + perp * wave

        # Update particles
        if dt > 0:
            self.particles = [p for p in self.particles if p.update(dt)]

        # Cache head/mouth/tail positions for ember spawns
        self._head_pos = Vector2(head)
        self._mouth_pos = self._head_pos + self.move_dir * 18

        tail_back = self._head_pos - self.move_dir * ((self.segment_count - 1) * self.segment_spacing)
        tail_phase = (self.t * 2 * math.pi * self.body_freq) + (self.segment_count - 1) * 0.35
        tail_offset = math.sin(tail_phase) * (self.body_amp * 0.25)
        self._tail_pos = tail_back + perp * tail_offset

        if random.random() < 0.32:
            self._spawn_ember(self._tail_pos, intensity=1.0)
        if random.random() < 0.07:
            self._spawn_ember(self._mouth_pos, intensity=1.5)

    def _body_points(self):
        # Generate a wavy serpentine body behind the head along move_dir.
        pts = []
        head = Vector2(self._head_pos)
        d = Vector2(self.move_dir)
        if d.length_squared() == 0:
            d = Vector2(1, 0)
        else:
            d = d.normalize()
        perp = Vector2(-d.y, d.x)
        for i in range(self.segment_count):
            back = head - d * (i * self.segment_spacing)
            # Wave amplitude tapers towards tail
            taper = 1.0 - (i / max(1, self.segment_count - 1))
            amp = self.body_amp * (0.25 + 0.75 * taper)
            phase = (self.t * 2 * math.pi * self.body_freq) + i * 0.35
            offset = math.sin(phase) * amp
            pts.append(back + perp * offset)
        return pts


    def _blit_rotated_cached(self, surface, img, center, angle_deg, cache_key):
        # Quantize angle to avoid rotating every frame for every segment
        quant = int(round(angle_deg / 8.0) * 8)
        key = (cache_key, quant)
        rot = self._rot_cache.get(key)
        if rot is None:
            rot = pygame.transform.rotate(img, -quant)
            self._rot_cache[key] = rot
            if len(self._rot_cache) > 220:
                # simple eviction: clear; keeps code tiny and avoids unbounded growth
                self._rot_cache.clear()
        rect = rot.get_rect(center=(int(center.x), int(center.y)))
        surface.blit(rot, rect)

    def _draw_snake_dragon(self, surface):
        pts = self._body_points()
        if not pts:
            return

        # If user provided an external realistic dragon image, use it.
        if self._external_image is not None:
            # Subtle bob + yaw
            angle = math.sin(self.t * 0.9) * 8.0
            scale = 0.55 + 0.05 * (0.5 + 0.5 * math.sin(self.t * 2.2))
            base_w, base_h = self._external_image.get_size()
            w = max(1, int(base_w * scale))
            h = max(1, int(base_h * scale))
            img = pygame.transform.smoothscale(self._external_image, (w, h))
            rot = pygame.transform.rotate(img, -angle)
            rect = rot.get_rect(center=(int(self._head_pos.x), int(self._head_pos.y)))
            surface.blit(rot, rect)
            return

        # Prefer sprite-based snake-dragon using existing assets
        if self._ensure_sprite_assets():
            # Draw body first, then tail and head on top so they stay visible.
            for i in range(len(pts) - 2, 0, -1):
                p = pts[i]
                nxt = pts[i - 1]
                d = (nxt - p)
                angle = math.degrees(math.atan2(d.y, d.x))
                self._blit_rotated_cached(surface, self._sprite_body, p, angle, 'body')

            # Tail (explicitly last, so it won't be covered by body segments)
            tail_i = len(pts) - 1
            tail_p = pts[tail_i]
            tail_prev = pts[tail_i - 1] if tail_i - 1 >= 0 else (tail_p + Vector2(1, 0))
            tail_d = (tail_p - tail_prev)
            tail_angle = math.degrees(math.atan2(tail_d.y, tail_d.x))
            tail_back = Vector2(math.cos(math.radians(tail_angle)), math.sin(math.radians(tail_angle)))
            tail_pos = tail_p + tail_back * 8
            self._blit_rotated_cached(surface, self._sprite_tail, tail_pos, tail_angle, 'tail')

            # Head
            head_p = pts[0]
            head_next = pts[1] if len(pts) > 1 else (head_p + Vector2(1, 0))
            head_d = (head_p - head_next)
            head_angle = math.degrees(math.atan2(head_d.y, head_d.x))
            head_forward = Vector2(math.cos(math.radians(head_angle)), math.sin(math.radians(head_angle)))
            head_pos = head_p + head_forward * 10
            self._blit_rotated_cached(surface, self._sprite_head, head_pos, head_angle, 'head')

            return

        # Palette aligned with the existing menu fire (no new theme colors)
        body_col = (35, 35, 40, 170)
        belly_col = (70, 70, 78, 110)
        outline = (0, 0, 0, 120)
        eye_col = (255, 255, 0, 210)
        horn_col = (240, 240, 240, 180)

        # Draw tail -> head segments for a smooth taper
        for i in range(len(pts) - 1, -1, -1):
            p = pts[i]
            tnorm = i / max(1, len(pts) - 1)
            radius = int(4 + (1.0 - tnorm) * 10)

            pygame.draw.circle(surface, body_col, (int(p.x), int(p.y)), radius)
            pygame.draw.circle(surface, outline, (int(p.x), int(p.y)), radius, 2)

            # Belly highlight
            belly_r = max(2, radius - 3)
            pygame.draw.circle(surface, belly_col, (int(p.x), int(p.y + radius * 0.25)), belly_r)

        # Tail tip (explicit) so the dragon reads as having a tail
        tail = pts[-1]
        tail_prev = pts[-2] if len(pts) > 1 else (tail + Vector2(1, 0))
        td = (tail - tail_prev)
        if td.length_squared() > 0:
            td = td.normalize()
        perp = Vector2(-td.y, td.x)
        tip = tail + td * 22
        w = 6
        tail_tri = [
            (int(tail.x + perp.x * w), int(tail.y + perp.y * w)),
            (int(tail.x - perp.x * w), int(tail.y - perp.y * w)),
            (int(tip.x), int(tip.y)),
        ]
        pygame.draw.polygon(surface, body_col, tail_tri)
        pygame.draw.polygon(surface, outline, tail_tri, 2)

        # Head details
        head = pts[0]
        head_r = 14
        pygame.draw.circle(surface, body_col, (int(head.x), int(head.y)), head_r)
        pygame.draw.circle(surface, outline, (int(head.x), int(head.y)), head_r, 2)

        # Soft glow around head
        glow_alpha = int(40 + 30 * (0.5 + 0.5 * math.sin(self.t * 2.2)))
        pygame.draw.circle(surface, (255, 150, 50, glow_alpha), (int(head.x), int(head.y)), head_r + 10)

        # Eye
        pygame.draw.circle(surface, eye_col, (int(head.x + 5), int(head.y - 2)), 2)

        # Horns
        horn1 = [(head.x + 2, head.y - 15), (head.x + 14, head.y - 10), (head.x + 5, head.y - 6)]
        horn2 = [(head.x - 2, head.y - 14), (head.x + 8, head.y - 8), (head.x, head.y - 6)]
        pygame.draw.polygon(surface, horn_col, [(int(x), int(y)) for x, y in horn1])
        pygame.draw.polygon(surface, horn_col, [(int(x), int(y)) for x, y in horn2])

        # Whiskers (thin lines)
        pygame.draw.line(surface, (255, 255, 255, 120), (int(head.x + 8), int(head.y + 2)),
                         (int(head.x + 30), int(head.y - 6)), 2)
        pygame.draw.line(surface, (255, 255, 255, 120), (int(head.x + 8), int(head.y + 6)),
                         (int(head.x + 28), int(head.y + 10)), 2)

    def draw(self, surface):
        # Draw particles behind the dragon so the UI stays readable
        for p in self.particles:
            p.draw(surface)

        self._draw_snake_dragon(surface)


menu_dragon_effect = None


class MenuDragonConvoy:
    """Three dragons (Red then Blue then Green) moving sunod-sunod, pa-side with slight paubos (diagonal)."""

    def __init__(self, width, height):
        self.bounds_w = int(width)
        self.bounds_h = int(height)
        self.t = 0.0
        # Lead dragon starts off the left side and moves diagonally (right + slight down)
        self.x = -180.0
        self.y = random.randint(max(80, int(height * 0.18)), max(100, int(height * 0.32)))
        self.speed = 170.0
        self.last_ms = None

        # Pick the exact dragons requested, with safe fallback
        red_name = 'Red Dragon' if 'Red Dragon' in dragons else (list(dragons.keys())[0] if dragons else None)
        blue_name = 'Blue Dragon' if 'Blue Dragon' in dragons else (list(dragons.keys())[1] if len(dragons) > 1 else red_name)
        green_name = 'Green Dragon' if 'Green Dragon' in dragons else (list(dragons.keys())[2] if len(dragons) > 2 else blue_name)

        self.red = MenuDragonEffect(width, height, dragon_name_override=red_name)
        self.blue = MenuDragonEffect(width, height, dragon_name_override=blue_name)
        self.green = MenuDragonEffect(width, height, dragon_name_override=green_name)

        # How far behind each follower dragon stays
        body_len = (self.red.segment_count - 1) * self.red.segment_spacing
        self.follow_distance = body_len + 160

        # Vertical stacking distance (blue under red, green under blue)
        # Keep it small enough that all 3 dragons remain visible
        self.stack_distance = int(min(max(130, self.follow_distance * 0.35), max(150, self.bounds_h * 0.22), 240))

        # Clamp initial y so Red/Blue/Green all fit on screen
        min_y = max(60, int(self.bounds_h * 0.12))
        max_y = int(self.bounds_h - 60 - 2 * self.stack_distance)
        if max_y < min_y:
            max_y = min_y
        self.y = random.randint(min_y, max_y)

        # Direction: straight pa-side (no paubos)
        self.move_dir = Vector2(1.0, 0.0)
        if self.move_dir.length_squared() > 0:
            self.move_dir = self.move_dir.normalize()

    def _dt(self):
        now = pygame.time.get_ticks()
        if self.last_ms is None:
            self.last_ms = now
            return 0.0
        dt = (now - self.last_ms) / 1000.0
        self.last_ms = now
        return max(0.0, min(0.05, dt))

    def update(self):
        dt = self._dt()
        self.t += dt
        # Move diagonally
        self.x += self.move_dir.x * self.speed * dt
        self.y += self.move_dir.y * self.speed * dt

        head = Vector2(self.x, self.y)

        # Followers are BELOW (not behind)
        down = Vector2(0, 1)
        blue_head = head + down * self.stack_distance
        green_head = head + down * (2 * self.stack_distance)

        # Wrap only after the last (green) dragon's tail exits the screen
        green_tail_clear = green_head - self.move_dir * ((self.green.segment_count - 1) * self.green.segment_spacing)
        if green_tail_clear.x > self.bounds_w + 260 or green_tail_clear.y > self.bounds_h + 260:
            self.x = -180.0
            # Pick a start y that keeps the stacked dragons visible
            min_y = max(60, int(self.bounds_h * 0.12))
            max_y = int(self.bounds_h - 60 - 2 * self.stack_distance)
            if max_y < min_y:
                max_y = min_y
            self.y = random.randint(min_y, max_y)

        self.red.update_state_vec(dt, self.t, head, self.move_dir)
        self.blue.update_state_vec(dt, self.t, blue_head, self.move_dir)
        self.green.update_state_vec(dt, self.t, green_head, self.move_dir)

    def draw(self, surface):
        # Draw lead (Red) then followers (Blue, Green)
        self.red.draw(surface)
        self.blue.draw(surface)
        self.green.draw(surface)


class MenuDragonRunner:
    """Runs a single MenuDragonEffect along either a horizontal or vertical lane."""

    def __init__(self, width, height, dragon_name, lane_index, start_mode='h_lr'):
        self.bounds_w = int(width)
        self.bounds_h = int(height)
        self.dragon = MenuDragonEffect(width, height, dragon_name_override=dragon_name)
        self.lane_index = int(lane_index)
        # Modes:
        # - h_lr: from left -> right
        # - h_rl: from right -> left
        # - v_td: from top -> down
        # - v_bu: from bottom -> up
        self.mode = start_mode
        self._mode_cycle = ['h_lr', 'v_td', 'h_rl', 'v_bu']
        self.speed = 170.0
        self._t = 0.0
        self._last_ms = None

        self._body_len = (self.dragon.segment_count - 1) * self.dragon.segment_spacing
        self._margin = 260

        self._reset_position(keep_mode=True)

    def _dt(self):
        now = pygame.time.get_ticks()
        if self._last_ms is None:
            self._last_ms = now
            return 0.0
        dt = (now - self._last_ms) / 1000.0
        self._last_ms = now
        return max(0.0, min(0.05, dt))

    def _lane_y(self):
        # Safe horizontal lanes: two near top, one near bottom
        lanes = [
            max(80, int(self.bounds_h * 0.18)),
            max(110, int(self.bounds_h * 0.26)),
            min(self.bounds_h - 120, int(self.bounds_h * 0.82)),
        ]
        return lanes[self.lane_index % len(lanes)]

    def _lane_x(self):
        # Safe vertical lanes near edges (avoid center buttons)
        lanes = [
            max(80, int(self.bounds_w * 0.12)),
            max(110, int(self.bounds_w * 0.22)),
            min(self.bounds_w - 120, int(self.bounds_w * 0.88)),
        ]
        return lanes[self.lane_index % len(lanes)]

    def _reset_position(self, keep_mode=False):
        if not keep_mode:
            try:
                idx = self._mode_cycle.index(self.mode)
            except ValueError:
                idx = 0
            self.mode = self._mode_cycle[(idx + 1) % len(self._mode_cycle)]

        if self.mode == 'h_lr':
            self.head_pos = Vector2(-180.0, float(self._lane_y()))
            self.move_dir = Vector2(1, 0)
        elif self.mode == 'h_rl':
            self.head_pos = Vector2(float(self.bounds_w + 180.0), float(self._lane_y()))
            self.move_dir = Vector2(-1, 0)
        elif self.mode == 'v_td':
            self.head_pos = Vector2(float(self._lane_x()), -180.0)
            self.move_dir = Vector2(0, 1)
        else:  # v_bu
            self.head_pos = Vector2(float(self._lane_x()), float(self.bounds_h + 180.0))
            self.move_dir = Vector2(0, -1)

    def update(self, shared_t=None):
        dt = self._dt()
        if shared_t is None:
            self._t += dt
            t = self._t
        else:
            t = float(shared_t)

        # Move
        self.head_pos += self.move_dir * (self.speed * dt)

        # Wrap only after tail is off-screen
        tail_clear = self.head_pos - self.move_dir * self._body_len

        if self.mode == 'h_lr':
            if tail_clear.x > self.bounds_w + self._margin:
                self._reset_position(keep_mode=False)
        elif self.mode == 'h_rl':
            if tail_clear.x < -self._margin:
                self._reset_position(keep_mode=False)
        elif self.mode == 'v_td':
            if tail_clear.y > self.bounds_h + self._margin:
                self._reset_position(keep_mode=False)
        else:  # v_bu
            if tail_clear.y < -self._margin:
                self._reset_position(keep_mode=False)

        self.dragon.update_state_vec(dt, t, self.head_pos, self.move_dir)

    def draw(self, surface):
        self.dragon.draw(surface)


class MenuDragonManager:
    """Runs 3 dragons simultaneously, each alternating between horizontal and vertical movement."""

    def __init__(self, width, height):
        self.bounds_w = int(width)
        self.bounds_h = int(height)
        self._t = 0.0
        self._last_ms = None

        preferred = ['Red Dragon', 'Blue Dragon', 'Green Dragon']
        available = [n for n in preferred if n in dragons]
        if not available:
            available = list(dragons.keys())

        # Start modes so you immediately see bottom-entry and right-entry too
        start_modes = ['h_lr', 'v_bu', 'h_rl']

        self.runners = []
        for i, name in enumerate(available[:3]):
            self.runners.append(MenuDragonRunner(self.bounds_w, self.bounds_h, name, lane_index=i, start_mode=start_modes[i % len(start_modes)]))

    def _dt(self):
        now = pygame.time.get_ticks()
        if self._last_ms is None:
            self._last_ms = now
            return 0.0
        dt = (now - self._last_ms) / 1000.0
        self._last_ms = now
        return max(0.0, min(0.05, dt))

    def update(self):
        dt = self._dt()
        self._t += dt
        for r in self.runners:
            r.update(shared_t=self._t)

    def draw(self, surface):
        for r in self.runners:
            r.draw(surface)


def draw_bubble_button(text, x, y, width, height, selected=False):
    base_color = (255, 165, 0)
    border_color = (200, 80, 0)
    highlight_color = (255, 200, 50)
    text_color = (255, 255, 255) if not selected else (255, 255, 0)

    rect = pygame.Rect(x, y, width, height)
    pygame.draw.rect(screen, border_color, rect, border_radius=20)
    inner_rect = rect.inflate(-6, -6)
    pygame.draw.rect(screen, base_color, inner_rect, border_radius=18)
    shine_rect = pygame.Rect(inner_rect.x, inner_rect.y, inner_rect.width, inner_rect.height // 2)
    pygame.draw.ellipse(screen, highlight_color, shine_rect)
    text_surface = render_text_with_outline(text, game_font, text_color, (0, 0, 0), 2)
    text_rect = text_surface.get_rect(center=rect.center)
    screen.blit(text_surface, text_rect)


def draw_menu():
    global menu_dragon_effect
    screen.blit(menu_bg, (0, 0))

    # Use scaled surface approach when window is not original size
    if scale_factor != 1.0:
        game_surface = pygame.Surface((original_width, original_height))

        # Use a scaled background for the game surface
        game_bg = pygame.transform.smoothscale(menu_bg, (original_width, original_height))
        game_surface.blit(game_bg, (0, 0))

        if menu_dragon_effect is None or menu_dragon_effect.bounds_w != original_width or menu_dragon_effect.bounds_h != original_height:
            menu_dragon_effect = MenuDragonManager(original_width, original_height)
        menu_dragon_effect.update()
        menu_dragon_effect.draw(game_surface)

        draw_title_with_fire_on_surface(game_surface)

        total_height = len(menu_options) * 80
        start_y = (original_height - total_height) // 2 + 30

        for i, option_text in enumerate(menu_options):
            selected = (i == menu_selected_index)

            display_text = option_text
            if i == 1:
                display_text = f"Difficulty: {selected_difficulty}"

            button_width = 400
            button_height = 60
            x = (original_width - button_width) // 2
            y = start_y + i * 80

            draw_bubble_button_on_surface(game_surface, display_text, x, y, button_width, button_height, selected)

        # Scale and center the game surface
        scaled_surface = pygame.transform.scale(game_surface, (int(original_width * scale_factor),
                                                               int(original_height * scale_factor)))
        screen.blit(scaled_surface, (offset_x, offset_y))
    else:
        if menu_dragon_effect is None or menu_dragon_effect.bounds_w != screen.get_width() or menu_dragon_effect.bounds_h != screen.get_height():
            menu_dragon_effect = MenuDragonManager(screen.get_width(), screen.get_height())
        menu_dragon_effect.update()
        menu_dragon_effect.draw(screen)

        draw_title_with_fire()

        total_height = len(menu_options) * 80
        start_y = (screen.get_height() - total_height) // 2 + 30

        for i, option_text in enumerate(menu_options):
            selected = (i == menu_selected_index)

            display_text = option_text
            if i == 1:
                display_text = f"Difficulty: {selected_difficulty}"

            button_width = 400
            button_height = 60
            x = (screen.get_width() - button_width) // 2
            y = start_y + i * 80

            draw_bubble_button(display_text, x, y, button_width, button_height, selected)

    pygame.display.update()


def draw_bubble_button_on_surface(surface, text, x, y, width, height, selected=False):
    base_color = (255, 165, 0)
    border_color = (200, 80, 0)
    highlight_color = (255, 200, 50)
    text_color = (255, 255, 255) if not selected else (255, 255, 0)

    rect = pygame.Rect(x, y, width, height)
    pygame.draw.rect(surface, border_color, rect, border_radius=20)
    inner_rect = rect.inflate(-6, -6)
    pygame.draw.rect(surface, base_color, inner_rect, border_radius=18)
    shine_rect = pygame.Rect(inner_rect.x, inner_rect.y, inner_rect.width, inner_rect.height // 2)
    pygame.draw.ellipse(surface, highlight_color, shine_rect)
    text_surface = render_text_with_outline(text, game_font, text_color, (0, 0, 0), 2)
    text_rect = text_surface.get_rect(center=rect.center)
    surface.blit(text_surface, text_rect)


def draw_title_with_fire_on_surface(surface, text="DRAGON SLITHER", y_pos=100, font_size=60):
    title_font = load_font(font_size)
    title_surface = render_text_with_outline(text, title_font, (255, 255, 0), (150, 50, 0), 4)
    title_rect = title_surface.get_rect(center=(surface.get_width() // 2, y_pos))

    # Fire particles
    if len(fire_particles) < 50:
        fire_particles.append([
            random.randint(title_rect.left, title_rect.right),
            title_rect.bottom,
            random.randint(2, 5)
        ])
    for particle in fire_particles[:]:
        particle[1] -= random.randint(1, 3)
        particle[0] += random.randint(-1, 1)
        pygame.draw.circle(surface, (255, random.randint(100, 200), 0), (particle[0], particle[1]), particle[2])
        particle[2] -= 0.05
        if particle[2] <= 0:
            fire_particles.remove(particle)

    surface.blit(title_surface, title_rect)


def draw_rank_badge(rank, x, y):
    """Draw a rank badge/medal for the leaderboard position."""
    badge_size = 40

    # Medal colors
    if rank == 1:
        badge_color = (255, 215, 0)  # Gold
        text_color = (0, 0, 0)
    elif rank == 2:
        badge_color = (192, 192, 192)  # Silver
        text_color = (0, 0, 0)
    elif rank == 3:
        badge_color = (205, 127, 50)  # Bronze
        text_color = (255, 255, 255)
    else:
        badge_color = (100, 100, 100)  # Gray
        text_color = (255, 255, 255)

    # Draw circle badge
    center = (x + badge_size // 2, y + badge_size // 2)
    pygame.draw.circle(screen, (0, 0, 0), center, badge_size // 2 + 2)  # Border
    pygame.draw.circle(screen, badge_color, center, badge_size // 2)

    # Draw rank number
    rank_text = render_text_with_outline(str(rank), font, text_color, (0, 0, 0), 1)
    rank_rect = rank_text.get_rect(center=center)
    screen.blit(rank_text, rank_rect)


def draw_how_to_play():
    """Draw the How to Play instructions screen."""
    screen.blit(menu_bg, (0, 0))

    # Instructions content
    instructions = [
        ("CONTROLS", True),  # True = header
        ("Arrow Keys - Move the dragon", False),
        ("ESC - Pause game / Open menu", False),
        ("M - Toggle music on/off", False),
        ("", False),  # Empty line
        ("GAMEPLAY", True),
        ("Eat food to grow longer and score points", False),
        ("Avoid hitting walls and obstacles", False),
        ("Don't run into your own tail!", False),
        ("", False),
        ("POWER-UPS", True),
        ("Golden food gives special abilities", False),
        ("Some let you pass through walls", False),
        ("Others make you invincible briefly", False),
        ("", False),
        ("TIPS", True),
        ("Plan your path ahead", False),
        ("Use the edges strategically", False),
        ("Higher difficulty = more points!", False),
    ]

    if scale_factor != 1.0:
        game_surface = pygame.Surface((original_width, original_height))
        game_bg = pygame.transform.smoothscale(menu_bg, (original_width, original_height))
        game_surface.blit(game_bg, (0, 0))

        draw_title_with_fire_on_surface(game_surface, "INSTRUCTION", y_pos=60, font_size=50)

        start_y = 130
        line_height = 35
        header_font = load_font(28)
        text_font = load_font(22)

        current_y = start_y
        for text, is_header in instructions:
            if text == "":
                current_y += 15
                continue
            if is_header:
                rendered = render_text_with_outline(text, header_font, (255, 215, 0), (0, 0, 0), 3)
            else:
                rendered = render_text_with_outline(text, text_font, (255, 255, 255), (0, 0, 0), 2)
            text_rect = rendered.get_rect(center=(original_width // 2, current_y))
            game_surface.blit(rendered, text_rect)
            current_y += line_height

        # Back instruction
        back_text = render_text_with_outline("Press ESC or click anywhere to go back", text_font, (150, 150, 150),
                                             (0, 0, 0), 2)
        back_rect = back_text.get_rect(center=(original_width // 2, original_height - 40))
        game_surface.blit(back_text, back_rect)

        scaled_surface = pygame.transform.scale(game_surface, (int(original_width * scale_factor),
                                                               int(original_height * scale_factor)))
        screen.blit(scaled_surface, (offset_x, offset_y))
    else:
        draw_title_with_fire("INSTRUCTION", y_pos=60, font_size=50)

        start_y = 130
        line_height = 35
        header_font = load_font(28)
        text_font = load_font(22)

        current_y = start_y
        for text, is_header in instructions:
            if text == "":
                current_y += 15
                continue
            if is_header:
                rendered = render_text_with_outline(text, header_font, (255, 215, 0), (0, 0, 0), 3)
            else:
                rendered = render_text_with_outline(text, text_font, (255, 255, 255), (0, 0, 0), 2)
            text_rect = rendered.get_rect(center=(screen.get_width() // 2, current_y))
            screen.blit(rendered, text_rect)
            current_y += line_height

        # Back instruction
        back_text = render_text_with_outline("Press ESC or click anywhere to go back", text_font, (150, 150, 150),
                                             (0, 0, 0), 2)
        back_rect = back_text.get_rect(center=(screen.get_width() // 2, screen.get_height() - 40))
        screen.blit(back_text, back_rect)

    pygame.display.update()


def draw_settings():
    """Draw the Settings screen."""
    screen.blit(menu_bg, (0, 0))

    def options_layout(w, h):
        slider_w = 460
        bar_h = 14
        center_x = int(w // 2)
        left = center_x - slider_w // 2

        bar_y1 = max(210, int(h * 0.38))
        bar_y2 = bar_y1 + 140

        music_bar = pygame.Rect(left, bar_y1, slider_w, bar_h)
        sfx_bar = pygame.Rect(left, bar_y2, slider_w, bar_h)

        back_w, back_h = 420, 60
        back_y = min(int(h - 160), bar_y2 + 85)
        back_rect = pygame.Rect(center_x - back_w // 2, back_y, back_w, back_h)

        return music_bar, sfx_bar, back_rect

    def _draw_round_icon_bg(surface, x, y, selected):
        """Orange circular icon, similar feel to the in-game menu icon."""
        cx, cy = int(x), int(y)
        r = 24

        # Shadow
        pygame.draw.circle(surface, (0, 0, 0), (cx, cy), r + 3)

        # Main fill
        fill = (255, 200, 50) if selected else (255, 165, 0)
        pygame.draw.circle(surface, fill, (cx, cy), r)

        # Subtle border
        pygame.draw.circle(surface, (200, 80, 0), (cx, cy), r, 2)
        return r

    def _draw_icon_mute_x(surface, cx, cy, r):
        # White X overlay
        color = (255, 255, 255)
        pad = 8
        pygame.draw.line(surface, color, (cx - r + pad, cy - r + pad), (cx + r - pad, cy + r - pad), 4)
        pygame.draw.line(surface, color, (cx - r + pad, cy + r - pad), (cx + r - pad, cy - r + pad), 4)

    def draw_music_icon(surface, x, y, selected, muted):
        cx, cy = int(x), int(y)
        r = _draw_round_icon_bg(surface, cx, cy, selected)

        color = (255, 255, 255)

        # Eighth-note: stem + flag + note head
        stem_w = 4
        stem_h = 22
        stem_x = cx + 6
        stem_y = cy - 15
        pygame.draw.rect(surface, color, (stem_x, stem_y, stem_w, stem_h), border_radius=2)

        # Flag
        pygame.draw.polygon(
            surface,
            color,
            [(stem_x + stem_w, stem_y + 3), (stem_x + stem_w + 12, stem_y + 8), (stem_x + stem_w, stem_y + 13)],
        )

        # Note head
        pygame.draw.ellipse(surface, color, pygame.Rect(cx - 8, cy + 6, 14, 10))

        if muted:
            _draw_icon_mute_x(surface, cx, cy, r)

    def draw_sfx_icon(surface, x, y, selected, muted):
        cx, cy = int(x), int(y)
        r = _draw_round_icon_bg(surface, cx, cy, selected)

        color = (255, 255, 255)
        # Speaker body
        body = [(cx - 12, cy - 8), (cx - 4, cy - 8), (cx + 5, cy - 14), (cx + 5, cy + 14), (cx - 4, cy + 8), (cx - 12, cy + 8)]
        pygame.draw.polygon(surface, color, body)

        # Sound waves
        pygame.draw.arc(surface, color, pygame.Rect(cx + 2, cy - 10, 16, 20), -0.75, 0.75, 3)
        pygame.draw.arc(surface, color, pygame.Rect(cx + 2, cy - 16, 24, 32), -0.75, 0.75, 3)

        if muted:
            _draw_icon_mute_x(surface, cx, cy, r)

    def draw_slider(surface, value, bar_rect, selected, icon_kind, muted):
        icon_x = bar_rect.x - 64
        icon_y = bar_rect.centery
        if icon_kind == 'music':
            draw_music_icon(surface, icon_x, icon_y, selected, muted)
        else:
            draw_sfx_icon(surface, icon_x, icon_y, selected, muted)

        track_color = (200, 80, 0)
        fill_color = (255, 165, 0)
        knob_color = (255, 200, 50) if selected else (230, 230, 230)

        # Track background
        pygame.draw.rect(surface, track_color, bar_rect, border_radius=8)

        # Fill
        fill_w = int(max(0, min(1.0, value)) * bar_rect.width)
        if fill_w > 0:
            fill_rect = pygame.Rect(bar_rect.x, bar_rect.y, fill_w, bar_rect.height)
            pygame.draw.rect(surface, fill_color, fill_rect, border_radius=8)

        # Knob
        knob_x = bar_rect.x + fill_w
        knob_x = max(bar_rect.left, min(bar_rect.right, knob_x))
        knob_center = (int(knob_x), int(bar_rect.centery))
        pygame.draw.circle(surface, (0, 0, 0), knob_center, 12)
        pygame.draw.circle(surface, knob_color, knob_center, 10)

    if scale_factor != 1.0:
        game_surface = pygame.Surface((original_width, original_height))
        game_bg = pygame.transform.smoothscale(menu_bg, (original_width, original_height))
        game_surface.blit(game_bg, (0, 0))

        draw_title_with_fire_on_surface(game_surface, "OPTIONS", y_pos=80, font_size=50)

        music_bar, sfx_bar, back_rect = options_layout(original_width, original_height)

        draw_slider(game_surface, music_volume, music_bar, selected=(settings_selected_index == 0), icon_kind='music', muted=music_muted)
        draw_slider(game_surface, sfx_volume, sfx_bar, selected=(settings_selected_index == 1), icon_kind='sfx', muted=sfx_muted)
        draw_bubble_button_on_surface(game_surface, "Back", back_rect.x, back_rect.y, back_rect.width, back_rect.height,
                                      selected=(settings_selected_index == 2))

        hint_font = load_font(18)
        hint = render_text_with_outline("Drag slider or use LEFT/RIGHT • ESC = Back", hint_font, (180, 180, 180), (0, 0, 0), 2)
        hint_rect = hint.get_rect(center=(original_width // 2, original_height - 50))
        game_surface.blit(hint, hint_rect)

        scaled_surface = pygame.transform.scale(game_surface, (int(original_width * scale_factor),
                                                               int(original_height * scale_factor)))
        screen.blit(scaled_surface, (offset_x, offset_y))
    else:
        draw_title_with_fire("OPTIONS", y_pos=80, font_size=50)

        music_bar, sfx_bar, back_rect = options_layout(screen.get_width(), screen.get_height())

        draw_slider(screen, music_volume, music_bar, selected=(settings_selected_index == 0), icon_kind='music', muted=music_muted)
        draw_slider(screen, sfx_volume, sfx_bar, selected=(settings_selected_index == 1), icon_kind='sfx', muted=sfx_muted)
        draw_bubble_button("Back", back_rect.x, back_rect.y, back_rect.width, back_rect.height,
                           selected=(settings_selected_index == 2))

        hint_font = load_font(18)
        hint = render_text_with_outline("Drag slider or use LEFT/RIGHT • ESC = Back", hint_font, (180, 180, 180), (0, 0, 0), 2)
        hint_rect = hint.get_rect(center=(screen.get_width() // 2, screen.get_height() - 50))
        screen.blit(hint, hint_rect)

    pygame.display.update()


def draw_leaderboard():
    """Draw the leaderboard screen showing top 10 scores."""
    screen.blit(menu_bg, (0, 0))

    if scale_factor != 1.0:
        game_surface = pygame.Surface((original_width, original_height))

        # Use a scaled background for the game surface
        game_bg = pygame.transform.smoothscale(menu_bg, (original_width, original_height))
        game_surface.blit(game_bg, (0, 0))

        draw_title_with_fire_on_surface(game_surface, "LEADERBOARD", y_pos=80, font_size=50)

        leaderboard = load_leaderboard()

        if not leaderboard:
            # No scores yet
            no_scores_text = render_text_with_outline(
                "No scores yet! Play some games!",
                game_font,
                (255, 255, 255),
                (0, 0, 0),
                3
            )
            no_scores_rect = no_scores_text.get_rect(center=(original_width // 2, original_height // 2))
            game_surface.blit(no_scores_text, no_scores_rect)
        else:
            # Display top scores with styled entries
            start_y = 140
            entry_height = 50
            entry_width = original_width - 100
            entry_x = 50

            for i, entry in enumerate(leaderboard):
                if i >= 10:  # Only show top 10
                    break

                rank = i + 1
                score = entry["score"]
                current_y = start_y + i * (entry_height + 5)

                # Draw entry background
                entry_rect = pygame.Rect(entry_x, current_y, entry_width, entry_height)

                # Background color based on rank
                if rank == 1:
                    bg_color = (255, 215, 0, 50)  # Gold with transparency
                elif rank == 2:
                    bg_color = (192, 192, 192, 50)  # Silver with transparency
                elif rank == 3:
                    bg_color = (205, 127, 50, 50)  # Bronze with transparency
                else:
                    bg_color = (100, 100, 100, 30)  # Gray with transparency

                # Create a surface for the transparent background
                bg_surface = pygame.Surface((entry_width, entry_height), pygame.SRCALPHA)
                bg_surface.fill(bg_color)
                game_surface.blit(bg_surface, (entry_x, current_y))

                # Draw border
                border_color = (255, 255, 255, 100) if rank > 3 else (255, 255, 255, 150)
                pygame.draw.rect(game_surface, border_color[:3], entry_rect, 2, border_radius=10)

                # Draw rank badge on the left
                badge_x = entry_x + 15
                badge_y = current_y + 5
                draw_rank_badge_on_surface(game_surface, rank, badge_x, badge_y)

                # Draw score on the right
                score_text = render_text_with_outline(
                    str(score),
                    game_font,
                    (255, 255, 255),
                    (0, 0, 0),
                    2
                )
                score_rect = score_text.get_rect(midright=(entry_x + entry_width - 20, current_y + entry_height // 2))
                game_surface.blit(score_text, score_rect)

        # Back to menu instruction
        back_text = render_text_with_outline(
            "Press ESCAPE to return to menu",
            small_font,
            (200, 200, 200),
            (0, 0, 0),
            1
        )
        back_rect = back_text.get_rect(center=(original_width // 2, original_height - 50))
        game_surface.blit(back_text, back_rect)

        scaled_surface = pygame.transform.scale(game_surface, (int(original_width * scale_factor),
                                                               int(original_height * scale_factor)))
        screen.blit(scaled_surface, (offset_x, offset_y))
    else:
        draw_title_with_fire("LEADERBOARD", y_pos=80, font_size=50)

        leaderboard = load_leaderboard()

        if not leaderboard:
            # No scores yet
            no_scores_text = render_text_with_outline(
                "No scores yet! Play some games!",
                game_font,
                (255, 255, 255),
                (0, 0, 0),
                3
            )
            no_scores_rect = no_scores_text.get_rect(center=(screen.get_width() // 2, screen.get_height() // 2))
            screen.blit(no_scores_text, no_scores_rect)
        else:
            # Display top scores with styled entries
            start_y = 140
            entry_height = 50
            entry_width = screen.get_width() - 100
            entry_x = 50

            for i, entry in enumerate(leaderboard):
                if i >= 10:  # Only show top 10
                    break

                rank = i + 1
                score = entry["score"]
                current_y = start_y + i * (entry_height + 5)

                # Draw entry background
                entry_rect = pygame.Rect(entry_x, current_y, entry_width, entry_height)

                # Background color based on rank
                if rank == 1:
                    bg_color = (255, 215, 0, 50)  # Gold with transparency
                elif rank == 2:
                    bg_color = (192, 192, 192, 50)  # Silver with transparency
                elif rank == 3:
                    bg_color = (205, 127, 50, 50)  # Bronze with transparency
                else:
                    bg_color = (100, 100, 100, 30)  # Gray with transparency

                # Create a surface for the transparent background
                bg_surface = pygame.Surface((entry_width, entry_height), pygame.SRCALPHA)
                bg_surface.fill(bg_color)
                screen.blit(bg_surface, (entry_x, current_y))

                # Draw border
                border_color = (255, 255, 255, 100) if rank > 3 else (255, 255, 255, 150)
                pygame.draw.rect(screen, border_color[:3], entry_rect, 2, border_radius=10)

                # Draw rank badge on the left
                badge_x = entry_x + 15
                badge_y = current_y + 5
                draw_rank_badge(rank, badge_x, badge_y)

                # Draw score on the right
                score_text = render_text_with_outline(
                    str(score),
                    game_font,
                    (255, 255, 255),
                    (0, 0, 0),
                    2
                )
                score_rect = score_text.get_rect(midright=(entry_x + entry_width - 20, current_y + entry_height // 2))
                screen.blit(score_text, score_rect)

        # Back to menu instruction
        back_text = render_text_with_outline(
            "Press ESCAPE to return to menu",
            small_font,
            (200, 200, 200),
            (0, 0, 0),
            1
        )
        back_rect = back_text.get_rect(center=(screen.get_width() // 2, screen.get_height() - 50))
        screen.blit(back_text, back_rect)

    pygame.display.update()


def draw_rank_badge_on_surface(surface, rank, x, y):
    """Draw a rank badge/medal on a specific surface for fullscreen compatibility."""
    badge_size = 40

    # Medal colors
    if rank == 1:
        badge_color = (255, 215, 0)  # Gold
        text_color = (0, 0, 0)
    elif rank == 2:
        badge_color = (192, 192, 192)  # Silver
        text_color = (0, 0, 0)
    elif rank == 3:
        badge_color = (205, 127, 50)  # Bronze
        text_color = (255, 255, 255)
    else:
        badge_color = (100, 100, 100)  # Gray
        text_color = (255, 255, 255)

    # Draw circle badge
    center = (x + badge_size // 2, y + badge_size // 2)
    pygame.draw.circle(surface, (0, 0, 0), center, badge_size // 2 + 2)  # Border
    pygame.draw.circle(surface, badge_color, center, badge_size // 2)

    # Draw rank number
    rank_text = render_text_with_outline(str(rank), font, text_color, (0, 0, 0), 1)
    rank_rect = rank_text.get_rect(center=center)
    surface.blit(rank_text, rank_rect)


def draw_title_with_fire(text="DRAGON SLITHER", y_pos=100, font_size=60):
    title_font = load_font(font_size)
    title_surface = render_text_with_outline(text, title_font, (255, 255, 0), (150, 50, 0), 4)
    title_rect = title_surface.get_rect(center=(screen.get_width() // 2, y_pos))

    # Fire particles (reused globally)
    if len(fire_particles) < 50:
        fire_particles.append([
            random.randint(title_rect.left, title_rect.right),
            title_rect.bottom,
            random.randint(2, 5)
        ])
    for particle in fire_particles[:]:
        particle[1] -= random.randint(1, 3)
        particle[0] += random.randint(-1, 1)
        pygame.draw.circle(screen, (255, random.randint(100, 200), 0), (particle[0], particle[1]), particle[2])
        particle[2] -= 0.05
        if particle[2] <= 0:
            fire_particles.remove(particle)

    screen.blit(title_surface, title_rect)


def draw_theme_menu():
    screen.blit(menu_bg, (0, 0))

    if scale_factor != 1.0:
        game_surface = pygame.Surface((original_width, original_height))

        # Use a scaled background for the game surface
        game_bg = pygame.transform.smoothscale(menu_bg, (original_width, original_height))
        game_surface.blit(game_bg, (0, 0))

        draw_title_with_fire_on_surface(game_surface, "Select Theme", y_pos=100, font_size=60)

        theme_names = list(themes.keys())
        thumbnail_width, thumbnail_height = THEME_THUMB_SIZE
        spacing = 40
        start_x = (original_width - (len(theme_names) * thumbnail_width +
                                     (len(theme_names) - 1) * spacing)) // 2
        y_pos = 250

        for i, theme_name in enumerate(theme_names):
            x_pos = start_x + i * (thumbnail_width + spacing)
            game_surface.blit(theme_thumbnails[theme_name], (x_pos, y_pos))
            name_text = render_text_with_outline(theme_name, game_font, (255, 255, 255), (0, 0, 0), 2)
            name_rect = name_text.get_rect(center=(x_pos + thumbnail_width / 2, y_pos + thumbnail_height + 30))
            game_surface.blit(name_text, name_rect)

            if i == theme_selected_index:
                border_rect = pygame.Rect(x_pos - 5, y_pos - 5, thumbnail_width + 10, thumbnail_height + 10)
                pygame.draw.rect(game_surface, (255, 215, 0), border_rect, 4, border_radius=10)
                pygame.draw.polygon(game_surface, (255, 215, 0), [
                    (x_pos + thumbnail_width / 2, y_pos - 20),
                    (x_pos + thumbnail_width / 2 - 15, y_pos - 35),
                    (x_pos + thumbnail_width / 2 + 15, y_pos - 35)
                ])

        scaled_surface = pygame.transform.scale(game_surface, (int(original_width * scale_factor),
                                                               int(original_height * scale_factor)))
        screen.blit(scaled_surface, (offset_x, offset_y))
    else:
        draw_title_with_fire("Select Theme", y_pos=100, font_size=60)

        theme_names = list(themes.keys())
        thumbnail_width, thumbnail_height = THEME_THUMB_SIZE
        spacing = 40
        start_x = (screen.get_width() - (len(theme_names) * thumbnail_width +
                                         (len(theme_names) - 1) * spacing)) // 2
        y_pos = 250

        for i, theme_name in enumerate(theme_names):
            x_pos = start_x + i * (thumbnail_width + spacing)
            screen.blit(theme_thumbnails[theme_name], (x_pos, y_pos))
            name_text = render_text_with_outline(theme_name, game_font, (255, 255, 255), (0, 0, 0), 2)
            name_rect = name_text.get_rect(center=(x_pos + thumbnail_width / 2, y_pos + thumbnail_height + 30))
            screen.blit(name_text, name_rect)

            if i == theme_selected_index:
                border_rect = pygame.Rect(x_pos - 5, y_pos - 5, thumbnail_width + 10, thumbnail_height + 10)
                pygame.draw.rect(screen, (255, 215, 0), border_rect, 4, border_radius=10)
                pygame.draw.polygon(screen, (255, 215, 0), [
                    (x_pos + thumbnail_width / 2, y_pos - 20),
                    (x_pos + thumbnail_width / 2 - 15, y_pos - 35),
                    (x_pos + thumbnail_width / 2 + 15, y_pos - 35)
                ])

    pygame.display.update()


def draw_dragon_menu():
    screen.blit(menu_bg, (0, 0))

    if scale_factor != 1.0:
        game_surface = pygame.Surface((original_width, original_height))

        # Use a scaled background for the game surface
        game_bg = pygame.transform.smoothscale(menu_bg, (original_width, original_height))
        game_surface.blit(game_bg, (0, 0))

        draw_title_with_fire_on_surface(game_surface, "Select Dragon", y_pos=100, font_size=60)

        dragon_names = list(dragons.keys())
        thumbnail_width, thumbnail_height = DRAGON_THUMB_SIZE
        spacing = 60
        start_x = (original_width - (len(dragon_names) * thumbnail_width +
                                     (len(dragon_names) - 1) * spacing)) // 2

        for i, dragon_name in enumerate(dragon_names):
            x_pos = start_x + i * (thumbnail_width + spacing)
            y_pos = 250
            game_surface.blit(dragon_thumbnails[dragon_name], (x_pos, y_pos))
            name_text = render_text_with_outline(dragon_name, game_font, (255, 255, 255), (0, 0, 0), 2)
            name_rect = name_text.get_rect(center=(x_pos + thumbnail_width / 2, y_pos + thumbnail_height + 30))
            game_surface.blit(name_text, name_rect)

            if i == dragon_selected_index:
                border_rect = pygame.Rect(x_pos - 5, y_pos - 5, thumbnail_width + 10, thumbnail_height + 10)
                pygame.draw.rect(game_surface, (255, 215, 0), border_rect, 4, border_radius=10)
                pygame.draw.polygon(game_surface, (255, 215, 0), [
                    (x_pos + thumbnail_width / 2, y_pos - 20),
                    (x_pos + thumbnail_width / 2 - 15, y_pos - 35),
                    (x_pos + thumbnail_width / 2 + 15, y_pos - 35)
                ])

        scaled_surface = pygame.transform.scale(game_surface, (int(original_width * scale_factor),
                                                               int(original_height * scale_factor)))
        screen.blit(scaled_surface, (offset_x, offset_y))
    else:
        draw_title_with_fire("Select Dragon", y_pos=100, font_size=60)

        dragon_names = list(dragons.keys())
        thumbnail_width, thumbnail_height = DRAGON_THUMB_SIZE
        spacing = 60
        start_x = (screen.get_width() - (len(dragon_names) * thumbnail_width +
                                         (len(dragon_names) - 1) * spacing)) // 2

        for i, dragon_name in enumerate(dragon_names):
            x_pos = start_x + i * (thumbnail_width + spacing)
            y_pos = 250
            screen.blit(dragon_thumbnails[dragon_name], (x_pos, y_pos))
            name_text = render_text_with_outline(dragon_name, game_font, (255, 255, 255), (0, 0, 0), 2)
            name_rect = name_text.get_rect(center=(x_pos + thumbnail_width / 2, y_pos + thumbnail_height + 30))
            screen.blit(name_text, name_rect)

            if i == dragon_selected_index:
                border_rect = pygame.Rect(x_pos - 5, y_pos - 5, thumbnail_width + 10, thumbnail_height + 10)
                pygame.draw.rect(screen, (255, 215, 0), border_rect, 4, border_radius=10)
                pygame.draw.polygon(screen, (255, 215, 0), [
                    (x_pos + thumbnail_width / 2, y_pos - 20),
                    (x_pos + thumbnail_width / 2 - 15, y_pos - 35),
                    (x_pos + thumbnail_width / 2 + 15, y_pos - 35)
                ])

    pygame.display.update()


def draw_game_over_screen(final_score):
    global high_score
    # Add score to leaderboard (this will also update high_score if needed)
    leaderboard = add_score_to_leaderboard(final_score)
    high_score = get_high_score()  # Update the global high_score

    screen.blit(menu_bg, (0, 0))

    def _game_over_option_rects(w, h):
        btn_w, btn_h = 180, 55
        gap = 40
        total_w = btn_w * 2 + gap
        start_x = (w - total_w) // 2
        y = 430
        yes_rect = pygame.Rect(start_x, y, btn_w, btn_h)
        no_rect = pygame.Rect(start_x + btn_w + gap, y, btn_w, btn_h)
        return yes_rect, no_rect

    if scale_factor != 1.0:
        game_surface = pygame.Surface((original_width, original_height))
        title_font = load_font(50)

        game_over_text = render_text_with_outline("GAME OVER", title_font, (255, 0, 0), (0, 0, 0), 4)
        score_text = render_text_with_outline(f"Final Score: {final_score}", game_font, (255, 255, 255), (0, 0, 0), 3)

        game_over_rect = game_over_text.get_rect(center=(original_width // 2, 150))
        score_rect = score_text.get_rect(center=(original_width // 2, 250))

        # Create a scaled version of menu background for the game surface
        game_bg = pygame.transform.smoothscale(menu_bg, (original_width, original_height))
        game_surface.blit(game_bg, (0, 0))
        game_surface.blit(game_over_text, game_over_rect)
        game_surface.blit(score_text, score_rect)

        # Show if this is a new high score
        if final_score > 0 and final_score == high_score and len(leaderboard) > 0:
            new_record_text = render_text_with_outline("NEW HIGH SCORE!", game_font, (255, 215, 0), (255, 0, 0), 3)
            new_record_rect = new_record_text.get_rect(center=(original_width // 2, 200))
            game_surface.blit(new_record_text, new_record_rect)

        # Try again prompt + Yes/No
        prompt_font = load_font(32)
        prompt = render_text_with_outline("Try Again?", prompt_font, (255, 255, 255), (0, 0, 0), 3)
        prompt_rect = prompt.get_rect(center=(original_width // 2, 360))
        game_surface.blit(prompt, prompt_rect)

        yes_rect, no_rect = _game_over_option_rects(original_width, original_height)
        draw_bubble_button_on_surface(game_surface, "Yes", yes_rect.x, yes_rect.y, yes_rect.width, yes_rect.height,
                          selected=(game_over_choice_index == 0))
        draw_bubble_button_on_surface(game_surface, "No", no_rect.x, no_rect.y, no_rect.width, no_rect.height,
                          selected=(game_over_choice_index == 1))

        # Scale and display
        scaled_surface = pygame.transform.scale(game_surface, (int(original_width * scale_factor),
                                                               int(original_height * scale_factor)))
        screen.blit(scaled_surface, (offset_x, offset_y))
    else:
        title_font = load_font(50)

        game_over_text = render_text_with_outline("GAME OVER", title_font, (255, 0, 0), (0, 0, 0), 4)
        score_text = render_text_with_outline(f"Final Score: {final_score}", game_font, (255, 255, 255), (0, 0, 0), 3)

        game_over_rect = game_over_text.get_rect(center=(screen.get_width() // 2, 150))
        score_rect = score_text.get_rect(center=(screen.get_width() // 2, 250))

        screen.blit(game_over_text, game_over_rect)
        screen.blit(score_text, score_rect)

        # Show if this is a new high score
        if final_score > 0 and final_score == high_score and len(leaderboard) > 0:
            new_record_text = render_text_with_outline("NEW HIGH SCORE!", game_font, (255, 215, 0), (255, 0, 0), 3)
            new_record_rect = new_record_text.get_rect(center=(screen.get_width() // 2, 200))
            screen.blit(new_record_text, new_record_rect)

        prompt_font = load_font(32)
        prompt = render_text_with_outline("Try Again?", prompt_font, (255, 255, 255), (0, 0, 0), 3)
        prompt_rect = prompt.get_rect(center=(screen.get_width() // 2, 360))
        screen.blit(prompt, prompt_rect)

        yes_rect, no_rect = _game_over_option_rects(screen.get_width(), screen.get_height())
        draw_bubble_button("Yes", yes_rect.x, yes_rect.y, yes_rect.width, yes_rect.height,
                   selected=(game_over_choice_index == 0))
        draw_bubble_button("No", no_rect.x, no_rect.y, no_rect.width, no_rect.height,
                   selected=(game_over_choice_index == 1))

    pygame.display.update()


def draw_countdown_overlay(start_time, total_seconds=countdown_seconds):
    """Draw the big countdown number on top of the current frame."""
    elapsed = pygame.time.get_ticks() - start_time
    # integer division ensures: 0-999ms => 3, 1000-1999 => 2, 2000-2999 =>1
    seconds_left = total_seconds - (elapsed // 1000)
    if seconds_left < 0:
        seconds_left = 0
    if seconds_left == 0:
        return  # nothing to draw (will switch to playing)

    if scale_factor != 1.0:
        # Draw overlay on game surface
        overlay = pygame.Surface((original_width, original_height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))

        # Get current screen reference and temporarily replace
        old_screen = globals()['screen']
        globals()['screen'] = overlay

        count_text = countdown_font.render(str(int(seconds_left)), True, (255, 255, 255))
        count_rect = count_text.get_rect(center=(original_width // 2, original_height // 2))
        # slightly outline
        outline = render_text_with_outline(str(int(seconds_left)), countdown_font, (255, 255, 255), (0, 0, 0), 6)
        outline_rect = outline.get_rect(center=count_rect.center)
        overlay.blit(outline, outline_rect)

        # Restore screen and scale overlay
        globals()['screen'] = old_screen
        scaled_overlay = pygame.transform.scale(overlay, (int(original_width * scale_factor),
                                                          int(original_height * scale_factor)))
        screen.blit(scaled_overlay, (offset_x, offset_y))
    else:
        # draw translucent dark overlay
        overlay = pygame.Surface((screen.get_width(), screen.get_height()), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        screen.blit(overlay, (0, 0))
        # draw number
        count_text = countdown_font.render(str(int(seconds_left)), True, (255, 255, 255))
        count_rect = count_text.get_rect(center=(screen.get_width() // 2, screen.get_height() // 2))
        # slightly outline
        outline = render_text_with_outline(str(int(seconds_left)), countdown_font, (255, 255, 255), (0, 0, 0), 6)
        outline_rect = outline.get_rect(center=count_rect.center)
        screen.blit(outline, outline_rect)


# -------------------- MAIN LOOP --------------------

def draw_ingame_menu():
    """Draw the in-game pause menu overlay with Resume, Restart, Home"""
    # Semi-transparent dark overlay
    overlay = pygame.Surface((screen.get_width(), screen.get_height()), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 160))
    screen.blit(overlay, (0, 0))

    # Menu panel background
    panel_width = 400
    panel_height = 340
    panel_x = (screen.get_width() - panel_width) // 2
    panel_y = (screen.get_height() - panel_height) // 2

    # Draw panel with rounded corners
    panel_surface = pygame.Surface((panel_width, panel_height), pygame.SRCALPHA)
    pygame.draw.rect(panel_surface, (40, 40, 40, 220), (0, 0, panel_width, panel_height), border_radius=20)
    pygame.draw.rect(panel_surface, (255, 165, 0), (0, 0, panel_width, panel_height), 3, border_radius=20)
    screen.blit(panel_surface, (panel_x, panel_y))

    # Title - "PAUSED"
    pause_title = render_text_with_outline("PAUSED", game_font, (255, 255, 0), (150, 50, 0), 3)
    pause_rect = pause_title.get_rect(center=(screen.get_width() // 2, panel_y + 50))
    screen.blit(pause_title, pause_rect)

    # Draw buttons
    button_width = 300
    button_height = 60
    button_x = (screen.get_width() - button_width) // 2
    start_y = panel_y + 100

    for i, option in enumerate(ingame_menu_options):
        selected = (i == ingame_menu_selected_index)
        y = start_y + i * 80
        draw_bubble_button(option, button_x, y, button_width, button_height, selected)


def get_ingame_menu_button_rects():
    """Return list of button rects for in-game menu"""
    panel_width = 400
    panel_height = 340
    panel_y = (screen.get_height() - panel_height) // 2
    button_width = 300
    button_height = 60
    button_x = (screen.get_width() - button_width) // 2
    start_y = panel_y + 100

    rects = []
    for i in range(len(ingame_menu_options)):
        y = start_y + i * 80
        rects.append(pygame.Rect(button_x, y, button_width, button_height))
    return rects


def quit_game():
    if WEB:
        return
    pygame.quit()
    sys.exit()


main_game = MAIN()

async def main():
    global adj_x, adj_y, animation_complete, apple, back_h, back_rect, back_w, back_y, background_img, bar_h, bar_y1, bar_y2, btn_h, btn_w, button_height, button_rect, button_rects, button_width, button_x, button_y, center_x, countdown_start, death_animation_start, death_particles, difficulty_speed, diffs, dragon_names, dragon_selected_index, dx, dy, elapsed, event, game_over_choice_index, game_state, gap, h, i, icon_offset_x, icon_r, icon_rect, idx, ingame_menu_selected_index, left, main_game, menu_selected_index, mouse_x, mouse_y, music_bar, music_icon, no_rect, obstacle_img, paused, rect, screen, selected_difficulty, selected_dragon, selected_theme, settings_dragging, settings_selected_index, sfx_bar, sfx_icon, show_ingame_menu, slider_w, spacing, start_x, start_y, t, theme_names, theme_selected_index, thumb_rect, thumbnail_height, thumbnail_width, total_height, total_w, w, x_pos, y, y_pos, yes_rect
    while True:
        await asyncio.sleep(0)  # hand control to the browser each frame
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                quit_game()

            # Global music toggle - M key works in any state
            if event.type == pygame.KEYDOWN and event.key == pygame.K_m:
                toggle_music()

            # Handle window resize events
            if event.type == pygame.VIDEORESIZE:
                screen = pygame.display.set_mode((event.w, event.h), pygame.RESIZABLE)
                handle_window_resize(event.w, event.h)

            if game_state == 'menu':
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_UP:
                        menu_selected_index = (menu_selected_index - 1) % len(menu_options)
                        play_menu_move_sound()
                    elif event.key == pygame.K_DOWN:
                        menu_selected_index = (menu_selected_index + 1) % len(menu_options)
                        play_menu_move_sound()
                    elif event.key == pygame.K_RETURN:

                        if menu_selected_index == 0:  # Start Game
                            game_state = 'theme_menu'

                        elif menu_selected_index == 1:  # Difficulty
                            diffs = list(difficulties.keys())
                            idx = diffs.index(selected_difficulty)
                            selected_difficulty = diffs[(idx + 1) % len(diffs)]
                            play_menu_move_sound()
                            difficulty_speed = difficulties[selected_difficulty]
                            pygame.time.set_timer(SCREEN_UPDATE, difficulty_speed)

                        elif menu_selected_index == 2:  # Settings
                            settings_selected_index = 0
                            game_state = 'settings'

                        elif menu_selected_index == 3:  # Instruction
                            game_state = 'how_to_play'

                        elif menu_selected_index == 4:  # Leaderboard
                            game_state = 'leaderboard'

                        elif menu_selected_index == 5:  # Exit
                            quit_game()

                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:  # Left mouse click
                    mouse_x, mouse_y = event.pos

                    # Adjust mouse coordinates for scaled display
                    if scale_factor != 1.0:
                        mouse_x = (mouse_x - offset_x) / scale_factor
                        mouse_y = (mouse_y - offset_y) / scale_factor

                    # Check which menu button was clicked
                    total_height = len(menu_options) * 80
                    start_y = (original_height - total_height) // 2 + 30
                    button_width = 400
                    button_height = 60
                    button_x = (original_width - button_width) // 2

                    for i in range(len(menu_options)):
                        button_y = start_y + i * 80
                        button_rect = pygame.Rect(button_x, button_y, button_width, button_height)
                        if button_rect.collidepoint(mouse_x, mouse_y):
                            if i != menu_selected_index:
                                play_menu_move_sound()
                            menu_selected_index = i
                            # Execute the selected option
                            if menu_selected_index == 0:  # Start Game
                                game_state = 'theme_menu'
                            elif menu_selected_index == 1:  # Difficulty
                                diffs = list(difficulties.keys())
                                idx = diffs.index(selected_difficulty)
                                selected_difficulty = diffs[(idx + 1) % len(diffs)]
                                play_menu_move_sound()
                                difficulty_speed = difficulties[selected_difficulty]
                                pygame.time.set_timer(SCREEN_UPDATE, difficulty_speed)
                            elif menu_selected_index == 2:  # Settings
                                settings_selected_index = 0
                                game_state = 'settings'
                            elif menu_selected_index == 3:  # Instruction
                                game_state = 'how_to_play'
                            elif menu_selected_index == 4:  # Leaderboard
                                game_state = 'leaderboard'
                            elif menu_selected_index == 5:  # Exit
                                quit_game()
                            break

            elif game_state == 'leaderboard':
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    game_state = 'menu'

            elif game_state == 'settings':
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_UP:
                        settings_selected_index = (settings_selected_index - 1) % len(settings_options)
                    elif event.key == pygame.K_DOWN:
                        settings_selected_index = (settings_selected_index + 1) % len(settings_options)
                    elif event.key == pygame.K_LEFT:
                        if settings_selected_index == 0:
                            set_music_volume(music_volume - 0.05)
                        elif settings_selected_index == 1:
                            set_sfx_volume(sfx_volume - 0.05)
                    elif event.key == pygame.K_RIGHT:
                        if settings_selected_index == 0:
                            set_music_volume(music_volume + 0.05)
                        elif settings_selected_index == 1:
                            set_sfx_volume(sfx_volume + 0.05)
                    elif event.key == pygame.K_RETURN:
                        if settings_selected_index == 2:  # Back
                            game_state = 'menu'
                    elif event.key == pygame.K_ESCAPE:
                        game_state = 'menu'
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    mouse_x, mouse_y = event.pos

                    if scale_factor != 1.0:
                        mouse_x = (mouse_x - offset_x) / scale_factor
                        mouse_y = (mouse_y - offset_y) / scale_factor

                    # Slider + Back hit-testing (must match draw_settings layout)
                    w = original_width if scale_factor != 1.0 else screen.get_width()
                    h = original_height if scale_factor != 1.0 else screen.get_height()

                    slider_w = 460
                    bar_h = 14
                    center_x = int(w // 2)
                    left = center_x - slider_w // 2
                    bar_y1 = max(210, int(h * 0.38))
                    bar_y2 = bar_y1 + 140
                    music_bar = pygame.Rect(left, bar_y1, slider_w, bar_h)
                    sfx_bar = pygame.Rect(left, bar_y2, slider_w, bar_h)
                    back_w, back_h = 420, 60
                    back_y = min(int(h - 160), bar_y2 + 85)
                    back_rect = pygame.Rect(center_x - back_w // 2, back_y, back_w, back_h)

                    # Icon positions (must match draw_settings)
                    icon_offset_x = 64
                    icon_r = 24
                    music_icon = (music_bar.x - icon_offset_x, int(music_bar.centery))
                    sfx_icon = (sfx_bar.x - icon_offset_x, int(sfx_bar.centery))

                    def set_from_x(bar_rect, x):
                        t = (x - bar_rect.left) / float(bar_rect.width)
                        return max(0.0, min(1.0, t))

                    def hit_icon(icon_center, x, y):
                        dx = x - icon_center[0]
                        dy = y - icon_center[1]
                        return (dx * dx + dy * dy) <= (icon_r * icon_r)

                    # Clicking the icon toggles mute/unmute
                    if hit_icon(music_icon, mouse_x, mouse_y):
                        settings_selected_index = 0
                        settings_dragging = None
                        toggle_music_mute()
                    elif hit_icon(sfx_icon, mouse_x, mouse_y):
                        settings_selected_index = 1
                        settings_dragging = None
                        toggle_sfx_mute()

                    elif music_bar.inflate(0, 20).collidepoint(mouse_x, mouse_y):
                        settings_selected_index = 0
                        settings_dragging = 0
                        set_music_volume(set_from_x(music_bar, mouse_x))
                    elif sfx_bar.inflate(0, 20).collidepoint(mouse_x, mouse_y):
                        settings_selected_index = 1
                        settings_dragging = 1
                        set_sfx_volume(set_from_x(sfx_bar, mouse_x))
                    elif back_rect.collidepoint(mouse_x, mouse_y):
                        settings_selected_index = 2
                        settings_dragging = None
                        game_state = 'menu'
                    else:
                        settings_dragging = None

                elif event.type == pygame.MOUSEMOTION:
                    if settings_dragging is None:
                        pass
                    else:
                        mouse_x, mouse_y = event.pos
                        if scale_factor != 1.0:
                            mouse_x = (mouse_x - offset_x) / scale_factor
                            mouse_y = (mouse_y - offset_y) / scale_factor

                        w = original_width if scale_factor != 1.0 else screen.get_width()
                        h = original_height if scale_factor != 1.0 else screen.get_height()
                        slider_w = 460
                        bar_h = 14
                        center_x = int(w // 2)
                        left = center_x - slider_w // 2
                        bar_y1 = max(210, int(h * 0.38))
                        bar_y2 = bar_y1 + 140
                        music_bar = pygame.Rect(left, bar_y1, slider_w, bar_h)
                        sfx_bar = pygame.Rect(left, bar_y2, slider_w, bar_h)

                        def set_from_x(bar_rect, x):
                            t = (x - bar_rect.left) / float(bar_rect.width)
                            return max(0.0, min(1.0, t))

                        if settings_dragging == 0:
                            set_music_volume(set_from_x(music_bar, mouse_x))
                        elif settings_dragging == 1:
                            set_sfx_volume(set_from_x(sfx_bar, mouse_x))

                elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                    settings_dragging = None

            elif game_state == 'how_to_play':
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    game_state = 'menu'
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    game_state = 'menu'

            elif game_state == 'theme_menu':
                # Allow keyboard left/right (and a/d) and mouse clicks to select theme
                if event.type == pygame.KEYDOWN:
                    if event.key in (pygame.K_LEFT, pygame.K_a):
                        theme_selected_index = (theme_selected_index - 1) % len(themes)
                        play_menu_move_sound()
                    elif event.key in (pygame.K_RIGHT, pygame.K_d):
                        theme_selected_index = (theme_selected_index + 1) % len(themes)
                        play_menu_move_sound()
                    elif event.key == pygame.K_RETURN:
                        # Apply selected theme and go to dragon selection
                        selected_theme = list(themes.keys())[theme_selected_index]
                        background_img = pygame.transform.smoothscale(themes[selected_theme]['bg'],
                                                                      (screen.get_width(), screen.get_height()))
                        apple = pygame.transform.scale(themes[selected_theme]['food'], (food_size, food_size))
                        obstacle_img = pygame.transform.scale(themes[selected_theme]['obstacle'],
                                                              (obstacle_size, obstacle_size))
                        game_state = 'dragon_menu'
                    elif event.key == pygame.K_ESCAPE:
                        game_state = 'menu'

                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    # Detect which thumbnail was clicked
                    theme_names = list(themes.keys())
                    thumbnail_width, thumbnail_height = THEME_THUMB_SIZE
                    spacing = 40

                    mouse_x, mouse_y = event.pos

                    # Adjust coordinates for scaling
                    if scale_factor != 1.0:
                        mouse_x = (mouse_x - offset_x) / scale_factor
                        mouse_y = (mouse_y - offset_y) / scale_factor
                        start_x = (original_width - (len(theme_names) * thumbnail_width +
                                                     (len(theme_names) - 1) * spacing)) // 2
                    else:
                        start_x = (screen.get_width() - (len(theme_names) * thumbnail_width +
                                                         (len(theme_names) - 1) * spacing)) // 2

                    y_pos = 250
                    for i in range(len(theme_names)):
                        x_pos = start_x + i * (thumbnail_width + spacing)
                        thumb_rect = pygame.Rect(x_pos, y_pos, thumbnail_width, thumbnail_height)
                        if thumb_rect.collidepoint(mouse_x, mouse_y):
                            if i != theme_selected_index:
                                play_menu_move_sound()
                            theme_selected_index = i
                            # Auto-select theme and move to dragon selection
                            selected_theme = list(themes.keys())[theme_selected_index]
                            background_img = pygame.transform.smoothscale(themes[selected_theme]['bg'],
                                                                          (screen.get_width(), screen.get_height()))
                            apple = pygame.transform.scale(themes[selected_theme]['food'], (food_size, food_size))
                            obstacle_img = pygame.transform.scale(themes[selected_theme]['obstacle'],
                                                                  (obstacle_size, obstacle_size))
                            game_state = 'dragon_menu'
                            break

            elif game_state == 'dragon_menu':
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_LEFT:
                        dragon_selected_index = (dragon_selected_index - 1) % len(dragons)
                        play_menu_move_sound()
                    elif event.key == pygame.K_RIGHT:
                        dragon_selected_index = (dragon_selected_index + 1) % len(dragons)
                        play_menu_move_sound()
                    elif event.key == pygame.K_RETURN:
                        selected_dragon = list(dragons.keys())[dragon_selected_index]
                        main_game = MAIN()
                        # start countdown instead of going straight to playing
                        countdown_start = pygame.time.get_ticks()
                        pygame.mixer.music.stop()  # Stop menu music when game starts
                        game_state = 'countdown'
                    elif event.key == pygame.K_ESCAPE:
                        game_state = 'theme_menu'

                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    dragon_names = list(dragons.keys())
                    thumbnail_width, thumbnail_height = DRAGON_THUMB_SIZE
                    spacing = 60

                    mouse_x, mouse_y = event.pos

                    # Adjust coordinates for scaling
                    if scale_factor != 1.0:
                        mouse_x = (mouse_x - offset_x) / scale_factor
                        mouse_y = (mouse_y - offset_y) / scale_factor
                        start_x = (original_width - (len(dragon_names) * thumbnail_width +
                                                     (len(dragon_names) - 1) * spacing)) // 2
                    else:
                        start_x = (screen.get_width() - (len(dragon_names) * thumbnail_width +
                                                         (len(dragon_names) - 1) * spacing)) // 2

                    y_pos = 250
                    for i in range(len(dragon_names)):
                        x_pos = start_x + i * (thumbnail_width + spacing)
                        thumb_rect = pygame.Rect(x_pos, y_pos, thumbnail_width, thumbnail_height)
                        if thumb_rect.collidepoint(mouse_x, mouse_y):
                            if i != dragon_selected_index:
                                play_menu_move_sound()
                            dragon_selected_index = i
                            # Double-click or immediate selection to start game
                            selected_dragon = list(dragons.keys())[dragon_selected_index]
                            main_game = MAIN()
                            countdown_start = pygame.time.get_ticks()
                            pygame.mixer.music.stop()  # Stop menu music when game starts
                            game_state = 'countdown'
                            break

            elif game_state == 'countdown':
                # Allow direction change during countdown but DO NOT update the game (snake won't move)
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_UP and main_game.snake.direction != Vector2(0, 1):
                        main_game.snake.direction = Vector2(0, -1)
                    elif event.key == pygame.K_DOWN and main_game.snake.direction != Vector2(0, -1):
                        main_game.snake.direction = Vector2(0, 1)
                    elif event.key == pygame.K_LEFT and main_game.snake.direction != Vector2(1, 0):
                        main_game.snake.direction = Vector2(-1, 0)
                    elif event.key == pygame.K_RIGHT and main_game.snake.direction != Vector2(-1, 0):
                        main_game.snake.direction = Vector2(1, 0)
                    elif event.key == pygame.K_ESCAPE:
                        show_ingame_menu = True
                        paused = True
                        ingame_menu_selected_index = 0
                        game_state = 'playing'
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    mouse_x, mouse_y = event.pos
                    adj_x = (mouse_x - offset_x) / scale_factor if scale_factor != 1.0 else mouse_x
                    adj_y = (mouse_y - offset_y) / scale_factor if scale_factor != 1.0 else mouse_y
                    icon_rect = main_game.get_menu_icon_rect()
                    if icon_rect.collidepoint(adj_x, adj_y):
                        show_ingame_menu = True
                        paused = True
                        ingame_menu_selected_index = 0
                        game_state = 'playing'
                # Ignore SCREEN_UPDATE here — movement will start only after countdown ends

            elif game_state == 'playing':
                if show_ingame_menu:
                    # Handle in-game menu events
                    if event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_UP:
                            ingame_menu_selected_index = (ingame_menu_selected_index - 1) % len(ingame_menu_options)
                            play_menu_move_sound()
                        elif event.key == pygame.K_DOWN:
                            ingame_menu_selected_index = (ingame_menu_selected_index + 1) % len(ingame_menu_options)
                            play_menu_move_sound()
                        elif event.key == pygame.K_RETURN:
                            if ingame_menu_selected_index == 0:  # Resume
                                show_ingame_menu = False
                                paused = False
                            elif ingame_menu_selected_index == 1:  # Restart
                                show_ingame_menu = False
                                paused = False
                                try:
                                    main_game.snake.on_powerup_end()
                                except Exception:
                                    pass
                                main_game = MAIN()
                                countdown_start = pygame.time.get_ticks()
                                game_state = 'countdown'
                            elif ingame_menu_selected_index == 2:  # Home
                                show_ingame_menu = False
                                paused = False
                                try:
                                    main_game.snake.on_powerup_end()
                                except Exception:
                                    pass
                                play_music('menu')  # Switch to menu music
                                game_state = 'menu'
                        elif event.key == pygame.K_ESCAPE:
                            show_ingame_menu = False
                            paused = False
                    elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                        mouse_x, mouse_y = event.pos
                        button_rects = get_ingame_menu_button_rects()
                        for i, rect in enumerate(button_rects):
                            if rect.collidepoint(mouse_x, mouse_y):
                                if i != ingame_menu_selected_index:
                                    play_menu_move_sound()
                                ingame_menu_selected_index = i
                                if i == 0:  # Resume
                                    show_ingame_menu = False
                                    paused = False
                                elif i == 1:  # Restart
                                    show_ingame_menu = False
                                    paused = False
                                    try:
                                        main_game.snake.on_powerup_end()
                                    except Exception:
                                        pass
                                    main_game = MAIN()
                                    countdown_start = pygame.time.get_ticks()
                                    game_state = 'countdown'
                                elif i == 2:  # Home
                                    show_ingame_menu = False
                                    paused = False
                                    try:
                                        main_game.snake.on_powerup_end()
                                    except Exception:
                                        pass
                                    play_music('menu')  # Switch to menu music
                                    game_state = 'menu'
                                break
                else:
                    if event.type == SCREEN_UPDATE:
                        main_game.update()
                        if not main_game.running:
                            try:
                                main_game.snake.on_powerup_end()
                            except Exception:
                                pass
                            # Start death animation instead of going directly to game_over
                            death_animation_start = pygame.time.get_ticks()
                            death_particles = create_death_particles(main_game.snake.body)
                            # Play game over sound
                            if game_over_sound:
                                game_over_sound.play()
                            game_state = 'death_animation'
                    if event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_UP and main_game.snake.direction != Vector2(0, 1):
                            main_game.snake.direction = Vector2(0, -1)
                        elif event.key == pygame.K_DOWN and main_game.snake.direction != Vector2(0, -1):
                            main_game.snake.direction = Vector2(0, 1)
                        elif event.key == pygame.K_LEFT and main_game.snake.direction != Vector2(1, 0):
                            main_game.snake.direction = Vector2(-1, 0)
                        elif event.key == pygame.K_RIGHT and main_game.snake.direction != Vector2(-1, 0):
                            main_game.snake.direction = Vector2(1, 0)
                        elif event.key == pygame.K_ESCAPE:
                            show_ingame_menu = True
                            paused = True
                            ingame_menu_selected_index = 0
                    elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                        mouse_x, mouse_y = event.pos
                        # Adjust mouse coordinates for scaled display
                        adj_x = (mouse_x - offset_x) / scale_factor if scale_factor != 1.0 else mouse_x
                        adj_y = (mouse_y - offset_y) / scale_factor if scale_factor != 1.0 else mouse_y
                        # Check if menu icon was clicked
                        icon_rect = main_game.get_menu_icon_rect()
                        if icon_rect.collidepoint(adj_x, adj_y):
                            show_ingame_menu = True
                            paused = True
                            ingame_menu_selected_index = 0


            elif game_state == 'game_over':
                if event.type == pygame.KEYDOWN:
                    if event.key in (pygame.K_LEFT, pygame.K_RIGHT):
                        game_over_choice_index = 1 - game_over_choice_index
                        play_menu_move_sound()
                    elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                        if game_over_choice_index == 0:
                            # Try again: restart with current settings
                            main_game = MAIN()
                            countdown_start = pygame.time.get_ticks()
                            game_state = 'countdown'
                        else:
                            play_music('menu')  # Switch to menu music
                            game_state = 'menu'
                    elif event.key == pygame.K_ESCAPE:
                        play_music('menu')
                        game_state = 'menu'
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:  # Left mouse click
                    mouse_x, mouse_y = event.pos

                    # Adjust mouse coordinates for scaled display
                    if scale_factor != 1.0:
                        mouse_x = (mouse_x - offset_x) / scale_factor
                        mouse_y = (mouse_y - offset_y) / scale_factor

                    # Button rects must match draw_game_over_screen()
                    w = original_width if scale_factor != 1.0 else screen.get_width()
                    btn_w, btn_h = 180, 55
                    gap = 40
                    total_w = btn_w * 2 + gap
                    start_x = (w - total_w) // 2
                    y = 430
                    yes_rect = pygame.Rect(start_x, y, btn_w, btn_h)
                    no_rect = pygame.Rect(start_x + btn_w + gap, y, btn_w, btn_h)

                    if yes_rect.collidepoint(mouse_x, mouse_y):
                        if game_over_choice_index != 0:
                            play_menu_move_sound()
                        game_over_choice_index = 0
                        main_game = MAIN()
                        countdown_start = pygame.time.get_ticks()
                        game_state = 'countdown'
                    elif no_rect.collidepoint(mouse_x, mouse_y):
                        if game_over_choice_index != 1:
                            play_menu_move_sound()
                        game_over_choice_index = 1
                        play_music('menu')
                        game_state = 'menu'

        if game_state == 'menu':
            draw_menu()
        elif game_state == 'settings':
            draw_settings()
        elif game_state == 'leaderboard':
            draw_leaderboard()
        elif game_state == 'how_to_play':
            draw_how_to_play()
        elif game_state == 'theme_menu':
            draw_theme_menu()
        elif game_state == 'dragon_menu':
            draw_dragon_menu()
        elif game_state == 'countdown':
            # draw the game frame (but do NOT call main_game.update())
            main_game.draw_elements()
            # overlay countdown number
            if countdown_start is None:
                countdown_start = pygame.time.get_ticks()
            elapsed = pygame.time.get_ticks() - countdown_start
            if elapsed >= countdown_seconds * 1000:
                # countdown finished -> start actual game
                play_music('game', selected_theme)
                game_state = 'playing'
                countdown_start = None
            else:
                draw_countdown_overlay(countdown_start, countdown_seconds)
            pygame.display.update()
            clock.tick(60)
        elif game_state == 'playing':
            main_game.draw_elements()
            if show_ingame_menu:
                draw_ingame_menu()
            pygame.display.update()
            clock.tick(60)
        elif game_state == 'death_animation':
            # Play death animation
            animation_complete = draw_death_animation(death_animation_start, main_game.snake.body, main_game.score)
            if animation_complete:
                game_state = 'game_over'
                game_over_choice_index = 0
            clock.tick(60)
        elif game_state == 'game_over':
            draw_game_over_screen(main_game.score)


asyncio.run(main())
