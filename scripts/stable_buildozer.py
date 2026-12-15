"""Process-local guard for the pinned Buildozer SDK package selector."""
import sys


def stable_versions(versions):
    stable = [v for v in versions if not v.is_prerelease and not v.is_devrelease]
    if not stable:
        raise RuntimeError("No stable Android Build Tools in SDK Manager listing")
    print("Stable Android Build Tools:", max(stable), flush=True)
    return stable


if __name__ == "__main__":
    from buildozer import Buildozer
    from buildozer.targets.android import TargetAndroid

    original = TargetAndroid._android_list_build_tools_versions
    TargetAndroid._android_list_build_tools_versions = lambda target: stable_versions(original(target))
    Buildozer().run_command(sys.argv[1:])
