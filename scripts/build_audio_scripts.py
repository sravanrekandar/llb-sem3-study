"""Export the Administrative Law dialogues as per-scene SSML and Google Vids copy."""
import json
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SUBJECT = 'administrative'
DIR = ROOT / 'data' / 'audio'
NS = 'http://www.w3.org/2001/10/synthesis'
ET.register_namespace('', NS)


def scene_ssml(text, pause_ms):
    speak = ET.Element(f'{{{NS}}}speak', {
        'version': '1.0', '{http://www.w3.org/XML/1998/namespace}lang': 'en'
    })
    speak.text = text
    ET.SubElement(speak, f'{{{NS}}}break', {'time': f'{pause_ms}ms'})
    return ET.tostring(speak, encoding='utf-8', xml_declaration=True)


def write_entry(archive, name, data):
    # Fixed ZIP metadata makes rebuilds from identical scripts byte-for-byte stable.
    info = zipfile.ZipInfo(name)
    archive.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED)


def main():
    clips = json.loads((DIR / f'{SUBJECT}.json').read_text())
    bank = json.loads((ROOT / f'data/answers/{SUBJECT}.json').read_text())
    subject = json.loads((ROOT / f'data/subjects/{SUBJECT}.json').read_text())
    # The separate short-discussion collection predates the previous-year additions.
    prompts = {q['id']: q['prompt'] for q in bank['questions'] if not q.get('paperRefs')}
    prompts.update({f'{part}-{topic}': answer['prompt']
                    for topic, parts in bank['topicAnswers'].items() for part, answer in parts.items()})
    prompts.update({'problem-' + p['id']: p['facts'] for p in subject['problems']
                    if not bank['problemAnswers'][p['id']].get('paperRefs')})
    if set(clips) != set(prompts):
        raise ValueError('Audio coverage differs from the Administrative Law question bank')

    target = DIR / f'{SUBJECT}-scripts.zip'
    with zipfile.ZipFile(target.with_suffix('.tmp'), 'w') as archive:
        write_entry(archive, 'README.txt',
                    'Each folder follows one question in the Administrative Law study guide.\n'
                    'In Google Vids, use one scene per turn. In Current scene, select the listed voice '
                    'and paste only its script line. Generate the four voiceovers in order.\n'
                    'Join the scenes at the original tempo. The study player lets each listener choose a speed.\n'
                    'Fola voices the student and Holt voices the tutor. Fola uses the [natural pace] cue.\n'
                    'The XML files are parallel SSML for a speech engine that accepts SSML. Each file '
                    'includes its turn-ending pause. Leave time after the follow-up question for recall.\n')
        for key, clip in clips.items():
            if len(clip['turns']) != 4:
                raise ValueError(f'{key} needs four speaker turns')
            lines = [prompts[key], clip['description']]
            for number, text in enumerate(clip['turns'], 1):
                student = number % 2 == 1
                voice = 'Fola' if student else 'Holt'
                role = 'Student' if student else 'Tutor'
                cue = '[natural pace] ' if student else ''
                lines.extend(['', f'Scene {number} · {role} · {voice}', cue + text])
                write_entry(archive, f'{key}/{number:02d}-{voice}.ssml',
                            scene_ssml(text, 650 if number == 3 else 220))
            write_entry(archive, f'{key}/google-vids.txt', '\n'.join(lines) + '\n')
            if 'fullEssay' in clip:
                full_copy = [prompts[key], 'Full model answer']
                for number, text in enumerate(clip['fullEssay']['turns'], 1):
                    voice = 'Fola' if number % 2 else 'Holt'
                    cue = '[natural pace] ' if number % 2 else ''
                    full_copy.extend(['', f'Scene {number} · {voice}', cue + text])
                    write_entry(archive, f'{key}/full-essay/{number:02d}-{voice}.ssml', scene_ssml(text, 350))
                write_entry(archive, f'{key}/full-essay/google-vids.txt', '\n'.join(full_copy) + '\n')
    target.with_suffix('.tmp').replace(target)


if __name__ == '__main__':
    main()
