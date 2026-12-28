#!/usr/bin/env python3
"""phone2007.py: makes a clean video look like it was filmed on a phone in 2007.

    python3 phone2007.py video.mp4 old.mp4
    python3 phone2007.py frames film.mp4 --sound sound.m4a     a folder of numbered pictures from Blender, 15 a second

What happens to the picture, in this order:
  1. 15 pictures a second, 640 pixels on the long side
  2. a cheap sensor: lifted blacks, lamps that burn out and glow, less colour
  3. a cheap lens: a little soft, red and blue one pixel apart
  4. noise, then the phone's own noise reduction smearing it
  5. MPEG-4 at 1000 kbit/s, what phones recorded back then
  6. back up to 1440 pixels for today's screens
Steps 2 to 4 are one ffmpeg filter in look.txt. Change the numbers there.

Needs Python 3 and ffmpeg.
"""
import argparse, os, re, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))


def run(*args):
    r = subprocess.run(args, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, errors='replace')
    if r.returncode:
        sys.exit(r.stderr.strip() or 'ffmpeg failed')
    return r.stdout.strip()


def seconds(path):
    return float(run('ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'default=nw=1:nk=1', path))


def pictures(folder):
    """frames/0001.png ... -> what ffmpeg needs to read them as a film"""
    names = sorted(n for n in os.listdir(folder) if re.search(r'\d+\.(png|jpe?g)$', n, re.I))
    if not names:
        sys.exit('No numbered pictures in ' + folder)
    head, number, ext = re.match(r'(.*?)(\d+)(\.\w+)$', names[0]).groups()
    names = [n for n in names if re.fullmatch(re.escape(head) + r'\d+' + re.escape(ext), n)]
    last = int(re.match(r'.*?(\d+)\.\w+$', names[-1])[1])
    if last - int(number) + 1 != len(names):
        sys.exit('%d pictures are missing between %s and %s' % (last - int(number) + 1 - len(names), names[0], names[-1]))
    pattern = os.path.join(folder, head.replace('%', '%%') + '%0' + str(len(number)) + 'd' + ext)
    return ['-framerate', '15', '-start_number', number, '-i', pattern], len(names) / 15


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('source', help='a video, or a folder of numbered pictures')
    p.add_argument('out', help='the .mp4 to write')
    p.add_argument('--sound', help='put this sound under it. If it is longer than the picture, the last picture stays and fades out')
    a = p.parse_args()
    for tool in ('ffmpeg', 'ffprobe'):
        if not shutil.which(tool):
            sys.exit(tool + ' not found. Get it from https://ffmpeg.org/download.html')
    if not os.path.exists(a.source):
        sys.exit(a.source + ' not found')

    folder = os.path.isdir(a.source)
    source, length = pictures(a.source) if folder else (['-i', a.source], None)
    stay = fade = ''
    cut = []
    if a.sound:
        length = length or seconds(a.source)
        total = max(length, seconds(a.sound))
        cut = ['-t', '%.3f' % total]
        if total > length:
            stay = 'tpad=stop_mode=clone:stop_duration=%.3f,' % (total - length)
            fade = 'fade=t=out:st=%.3f:d=1.2,' % (total - 1.3)
    look = open(os.path.join(HERE, 'look.txt'), encoding='utf-8').read().strip()
    small = "scale='if(gte(iw,ih),640,-2)':'if(gte(iw,ih),-2,640)':flags=area,setsar=1"
    big = "scale='trunc(iw*1.125)*2':'trunc(ih*1.125)*2':flags=bicubic,noise=alls=2:allf=t,fps=30,%sformat=yuv420p,setsar=1" % fade
    sound = ['-i', a.sound] if a.sound else [] if folder else ['-i', a.source]

    with tempfile.TemporaryDirectory() as tmp:
        old = os.path.join(tmp, 'phone.avi')
        run('ffmpeg', '-y', '-v', 'error', *source, '-an', '-vf', 'fps=15,%s%s,%s' % (stay, small, look), *cut,
            '-c:v', 'mpeg4', '-b:v', '1000k', '-maxrate', '1300k', '-bufsize', '700k', '-g', '45', old)
        run('ffmpeg', '-y', '-v', 'error', '-i', old, *sound, '-map', '0:v', *(['-map', '1:a?'] if sound else []), '-vf', big, *cut,
            '-c:v', 'libx264', '-crf', '23', '-preset', 'slow', '-x264-params', 'aq-mode=3:aq-strength=1.0', '-maxrate', '5M', '-bufsize', '10M',
            '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', a.out)
    print('%s, %.1f s' % (a.out, seconds(a.out)))


if __name__ == '__main__':
    main()
