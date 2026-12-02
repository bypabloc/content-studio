"""Servicio motion.analyze (spec 049, AC-5)."""

import sys

from content_studio.services import motion_analyze


def test_validate_requires_an_existing_video_and_a_threshold_between_0_and_1(tmp_path):
    video = tmp_path / 'ref.mp4'
    video.write_bytes(b'')

    assert motion_analyze.validate({'input': str(video)}) == []
    assert [e['code'] for e in motion_analyze.validate({'input': str(tmp_path / 'no.mp4')})] == ['input_not_found']
    assert [e['code'] for e in motion_analyze.validate({'input': str(video), 'scene_threshold': 2})] == [
        'invalid_scene_threshold'
    ]


def test_build_command_runs_analyze_main(tmp_path):
    command = motion_analyze.build_command({'input': 'ref.mp4', 'scene_threshold': 0.25}, tmp_path)

    assert command[:3] == [sys.executable, '-m', 'content_studio.motion.analyze_main']
    assert command[command.index('--scene-threshold') + 1] == '0.25'
    assert command[-1] == str(tmp_path)
    assert motion_analyze.RESOURCE == 'cpu'


def test_result_reads_the_analysis_summary(tmp_path):
    assert motion_analyze.result(tmp_path) is None
    (tmp_path / 'result.json').write_text('{"cuts": 5}', encoding='utf-8')
    assert motion_analyze.result(tmp_path) == '{"cuts": 5}'
