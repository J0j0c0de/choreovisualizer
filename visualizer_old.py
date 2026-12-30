import wave
import numpy as np
import math


import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.ticker import MultipleLocator
from matplotlib.ticker import FuncFormatter
from matplotlib.patches import Rectangle





class Visualization:

    #filename: .wav file, lyricfile: .lrc file, bpm: speed of song, offset: audio - beat offset in ms, count: What beats shall be highlighted
    def __init__(self, filename, lyricfile=None, bpm=None, offset=None, count=None):
        self.filename = filename
        self.bpm = bpm
        self.offset = offset
        self.count = count
        wav_obj = wave.open(filename, 'rb')
        sample_freq = wav_obj.getframerate()
        n_samples = wav_obj.getnframes()
        self.t_audio = n_samples/sample_freq
        n_channels = wav_obj.getnchannels()
        signal_wave = wav_obj.readframes(n_samples)
        signal_array = np.frombuffer(signal_wave, dtype=np.int16)
        self.times = np.linspace(0, n_samples/sample_freq, num=n_samples)
        if n_channels == 1:
            print("mono")
            self.channels = [signal_array[0::2]] 
        else:
            print("stereo")
            self.channels = [signal_array[0::2], signal_array[1::2]]
            

        if lyricfile:

            file=open(lyricfile, "r")
            self.lyrics=file.readlines()

            print("lyrics: ", self.lyrics)

        else:

            print("no lyrics")



    def plotFile(self, channel_id, filename, dpi=None):

        fig, axes = plt.subplots(1, 2, figsize=(20, 100), sharey=False, dpi=dpi, gridspec_kw={'width_ratios': [6, 1]})

        wave_id = 1
        lyrics_id = 0

        axes[wave_id].plot(self.channels[channel_id], self.times, color='black', linewidth=2)
        axes[wave_id].set_ylim(self.t_audio, 0)
        axes[wave_id].set_xlim(-50000, 50000)
        #     axes[1].yaxis.set_major_locator(MultipleLocator(2))  # every 2 units
        # Set ticks every 1 unit
        axes[wave_id].yaxis.set_major_locator(MultipleLocator(10))
        axes[wave_id].yaxis.set_minor_locator(MultipleLocator(1))

        # Force numeric labels
        axes[wave_id].yaxis.set_major_formatter(FuncFormatter(lambda val, pos: f"{int(val // 60)}:{int(val % 60):02d}"))

        # Increase label visibility
        axes[wave_id].tick_params(axis='y', labelsize=25, direction='in', length=6, width=6)
        axes[wave_id].yaxis.tick_right();
        axes[wave_id].set_xticks([])

        axes[wave_id].spines["left"].set_visible(False)
        axes[wave_id].spines["bottom"].set_visible(False)
        axes[wave_id].spines["top"].set_visible(False)


        axes[lyrics_id].set_ylim(1, 0)

        axes[lyrics_id].spines["left"].set_visible(False)
        axes[lyrics_id].spines["bottom"].set_visible(False)
        axes[lyrics_id].spines["top"].set_visible(False)


        normal_offset = (self.offset/1000)/self.t_audio

        beat_spacing = 1/((self.t_audio/60)*self.bpm)
        axes[lyrics_id].yaxis.set_minor_locator(MultipleLocator(beat_spacing, offset=normal_offset))

        axes[lyrics_id].yaxis.set_major_locator(MultipleLocator(self.count*beat_spacing, offset=normal_offset))

        axes[lyrics_id].tick_params(axis='y', labelsize=25, direction='in', length=6, width=6)
        axes[lyrics_id].yaxis.set_minor_formatter(FuncFormatter(lambda val, pos: f"{round(((val-normal_offset) % ((beat_spacing*8))*1/(beat_spacing)))+1}"))
        axes[lyrics_id].yaxis.set_major_formatter("1")
        axes[lyrics_id].yaxis.tick_right();
        axes[lyrics_id].set_xticks([])

        for i in range(0, int(1/beat_spacing)):

            if i%2:
                axes[lyrics_id].add_patch(Rectangle(
                    (0, i*beat_spacing),
                    1,
                    beat_spacing,
                    facecolor="black",
                    alpha=0.05
                ));

            if i%16 == 0:
                axes[lyrics_id].add_patch(Rectangle(
                    (0, i*beat_spacing),
                    1,
                    beat_spacing*8,
                    facecolor="black",
                    alpha=0.05
                ));

                

        for l in self.lyrics:
            stamp = l.split(' ')[0]
            text = l[11:-1]
            time_ms = int(stamp[1:-1].split(':')[0]) *60*1000 + int(stamp.split('.')[0].split(':')[1]) * 1000 + int(stamp[1:-1].split('.')[1])

            time_normal = (time_ms/(self.t_audio * 1000))

            axes[lyrics_id].text(0.01, time_normal, text, fontsize=14, color='black', ha='left', va='center', bbox={'facecolor': 'white', 'pad': 5})

        plt.tight_layout()

        fig.savefig(filename, dpi=dpi)
        
visualization = Visualization("/home/developer/Choreo/MitDir/mitdir.wav", "mitdir.lrc", 113, 0, 8)
visualization.plotFile(0, "visual.png", dpi=100);
