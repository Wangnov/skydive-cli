import os
from hatchling.builders.hooks.plugin.interface import BuildHookInterface


class NativeWheel(BuildHookInterface):
    def initialize(self, version, build_data):
        platform = os.environ['SKYDIVE_WHEEL']
        binary = {'win_amd64': 'skydive.exe', 'macosx_14_0_universal2': 'skydive'}[platform]
        build_data['tag'] = 'py3-none-' + platform
        build_data['pure_python'] = False
        build_data['force_include'] = {
            'native/' + binary: 'skydive_cli/' + binary,
            'skills/skydive/SKILL.md': 'skydive_cli/SKILL.md',
        }
