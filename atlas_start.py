"""
Starts the packaged Atlas. Python keeps what it imports compiled, but not the script it is given: so that
script is this small one. On Linux it also has WebKit start up beside Python's own imports (atlas_warm.py).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "lib")]

if sys.platform.startswith("linux"):
    import atlas_warm
    atlas_warm.begin()
import atlas  # noqa: E402

if __name__ == "__main__":
    atlas.main()
