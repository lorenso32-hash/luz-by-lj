"""
Def Poetry Slam (CBH x Concert Crashers) client gallery -> def-poetry-slam.html

Page-specific build config for tools/build_client_page.py (mini-gallery mode).
Edit the lists below (order = display order) and re-run from the Luz By LJ root:

    python3 tools/pages/def_poetry_slam.py

Photo sizes/dimensions are fetched live from Cloudinary (folder below), and every
zip link is re-signed on each run.
"""
import os, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
os.chdir(ROOT)
sys.path.insert(0, str(ROOT / "tools"))

import requests
import cloudinary, cloudinary.utils
from dotenv import load_dotenv
from build_client_page import build

load_dotenv(ROOT / ".env")
cloudinary.config(cloud_name=os.getenv("CLOUDINARY_CLOUD_NAME"), api_key=os.getenv("CLOUDINARY_API_KEY"),
                  api_secret=os.getenv("CLOUDINARY_API_SECRET"))

FOLDER = "Concert Crashers/Def Poetry Slam 1"
OUT = "def-poetry-slam.html"
HERO = "Def_Poetry_Slam-2-6_lafovy"   # also stays in its mini gallery
DRIVE = "https://drive.google.com/drive/folders/1_RTcmaeMpsYYmQD1ioGcj9UjwDoT1Y9F"
MESSAGE = ("It was great to be part of this event, and I'm looking forward to the next ones!\n\n"
           "If you have any questions about your photos, feel free to email me at LuzByLJ@gmail.com, "
           "or click the Book Now button for an official inquiry.")

# One list per performer (no labels shown), in performance order
POETS = [
    [
        "Def_Poetry_Slam-25_db74uq",
        "Def_Poetry_Slam-15_xofpzt",
        "Def_Poetry_Slam_1-51_gaikz6",
        "Def_Poetry_Slam_1-52_y0suwu",
        "Def_Poetry_Slam_1-53_qmwf2w",
        "Def_Poetry_Slam_1-54_rjqrud",
        "Def_Poetry_Slam-22_mwwln6",
    ],
    [
        "Def_Poetry_Slam_1-57_wn4eco",
        "Def_Poetry_Slam_1-77_amyv42",
        "Def_Poetry_Slam_1-78_p6qazn",
        "Def_Poetry_Slam_1-79_kvskoe",
        "Def_Poetry_Slam-19_lvtmdy",
        "Def_Poetry_Slam_1-81_nnch2z",
        "Def_Poetry_Slam_1-82_r3jczh",
        "Def_Poetry_Slam_1-83_lckqel",
    ],
    [
        "Def_Poetry_Slam-31_aegaxp",
    ],
    [
        "Def_Poetry_Slam-2-7_bhpbq7",
        "Def_Poetry_Slam-24_xxqfm8",
        "Def_Poetry_Slam-32_casy8i",
    ],
    [
        "Def_Poetry_Slam-11_jx2sqa",
        "Def_Poetry_Slam-3-3_x6cfbj",
        "Def_Poetry_Slam-2-2_gnoyaf",
        "Def_Poetry_Slam-7_nwxu9j",
    ],
    [
        "Def_Poetry_Slam-4-4_shpb7l",
        "Def_Poetry_Slam-3-7_el4fmq",
        "Def_Poetry_Slam-2-8_l0swdb",
        "Def_Poetry_Slam-33_itzblu",
    ],
    [
        "Def_Poetry_Slam_1-73_q0gly6",
        "Def_Poetry_Slam_1-74_it61rw",
        "Def_Poetry_Slam_1-75_jbydrj",
        "Def_Poetry_Slam_1-76_zdqvd4",
    ],
    [
        "Def_Poetry_Slam_1-84_smoqyk",
        "Def_Poetry_Slam_1-85_j6pog5",
    ],
    [
        "Def_Poetry_Slam_1-86_eompic",
        "Def_Poetry_Slam_1-87_kvx48d",
        "Def_Poetry_Slam_1-88_hcj9jm",
        "Def_Poetry_Slam_1-89_cnkcgb",
        "Def_Poetry_Slam-3-5_yacdbg",
        "Def_Poetry_Slam-2-5_sctpen",
        "Def_Poetry_Slam-13_s1mf5n",
    ],
    [
        "Def_Poetry_Slam_1-93_ez2uvd",
        "Def_Poetry_Slam_1-94_w5ycto",
        "Def_Poetry_Slam_1-95_frv8gv",
    ],
    [
        "Def_Poetry_Slam_1-96_uhyz3p",
        "Def_Poetry_Slam_1-97_e8hh0l",
        "Def_Poetry_Slam_1-98_azi04h",
        "Def_Poetry_Slam_1-99_t7ciqr",
    ],
    [
        "Def_Poetry_Slam_1-100_cfitcp",
        "Def_Poetry_Slam_1-101_nlk3od",
        "Def_Poetry_Slam_1-102_nzvoto",
    ],
    [
        "Def_Poetry_Slam-5-2_xwteoi",
        "Def_Poetry_Slam-4-2_nsijj0",
        "Def_Poetry_Slam-3-4_qsxphz",
        "Def_Poetry_Slam_1-113_mh66gp",
    ],
    [
        "Def_Poetry_Slam_1-117_asx9um",
        "Def_Poetry_Slam-3_bffzsa",
        "Def_Poetry_Slam_1-114_mdzrrb",
        "Def_Poetry_Slam_1-119_kk4amh",
        "Def_Poetry_Slam-23_lzzfdd",
        "Def_Poetry_Slam-26_mnvdut",
        "Def_Poetry_Slam-20_rcbavp",
    ],
]

# Unlabeled "around the show" group (NACA group shots + host)
AROUND = [
        "Def_Poetry_Slam-3-2_apr0b8",
        "Def_Poetry_Slam-2-3_icjc8s",
        "Def_Poetry_Slam-5_huyugs",
        "Def_Poetry_Slam-8_f2czfx",
    ]

# Music section (only labeled part of the page) — always last
BURQUE_SOL = [
        "Def_Poetry_Slam-28_b2gyd4",   # previous hero
        "Def_Poetry_Slam_1_a0l52p",
        "Def_Poetry_Slam_1-2_osgdpm",
        "Def_Poetry_Slam_1-3_rzb373",
        "Def_Poetry_Slam_1-4_weslpm",
        "Def_Poetry_Slam_1-7_zx2ncw",
        "Def_Poetry_Slam_1-8_gpi8d1",
        "Def_Poetry_Slam_1-10_oinyel",
        "Def_Poetry_Slam_1-11_c7sw3z",
        "Def_Poetry_Slam_1-12_i3bwfn",
        "Def_Poetry_Slam_1-14_qd5nbu",
        "Def_Poetry_Slam-29_bnb3a4",
        "Def_Poetry_Slam-21_cmbts7",
        "Def_Poetry_Slam-18_on7tw9",
        "Def_Poetry_Slam-27_yh11at",
        "Def_Poetry_Slam_1-25_qry0du",
        "Def_Poetry_Slam_1-27_h33xom",
        "Def_Poetry_Slam_1-28_bx90er",
        "Def_Poetry_Slam-17_wapq6o",
        "Def_Poetry_Slam-4-3_w31iab",
        "Def_Poetry_Slam-3-6_ujctjg",
        "Def_Poetry_Slam-2-6_lafovy",
        "Def_Poetry_Slam-16_fbtbje",
        "Def_Poetry_Slam_1-35_exrawy",
        "Def_Poetry_Slam_1-36_a1df0w",
        "Def_Poetry_Slam_1-37_iqtjif",
        "Def_Poetry_Slam-14_c5k3sd",
        "Def_Poetry_Slam-12_jykv91",
        "Def_Poetry_Slam_1-42_naycbu",
        "Def_Poetry_Slam_1-43_ypiu2m",
        "Def_Poetry_Slam_1-44_r0vorh",
        "Def_Poetry_Slam-30_z3qppe",
        "Def_Poetry_Slam_1-46_chfefn",
        "Def_Poetry_Slam_1-47_kezj9k",
        "Def_Poetry_Slam_1-48_onprqi",
        "Def_Poetry_Slam-4_erh3zg",
        "Def_Poetry_Slam-2_cretpw",
        "Def_Poetry_Slam-9_zzqv36",
        "Def_Poetry_Slam_slvfbf",
        "Def_Poetry_Jam-2-2_r4iqvz",
        "Def_Poetry_Jam-2_lnaefp",
    ]

ZIP_CAP = 85 * 1024 ** 2   # Cloudinary archive cap is ~100MB; stay under with margin


def fetch_meta():
    a = (os.getenv("CLOUDINARY_API_KEY"), os.getenv("CLOUDINARY_API_SECRET"))
    r = requests.post(f"https://api.cloudinary.com/v1_1/{os.getenv('CLOUDINARY_CLOUD_NAME')}/resources/search",
                      auth=a, json={"expression": f'asset_folder="{FOLDER}"', "max_results": 500,
                                    "fields": ["public_id", "bytes", "width", "height"]}).json()
    return {x["public_id"]: x for x in r["resources"]}


def zip_url(pids, name):
    return cloudinary.utils.download_archive_url(public_ids=pids, target_format="zip", target_public_id=name,
                                                 mode="download", expires_at=9999999999, timestamp=int(time.time()))


def chunk(pids, size):
    out, cur, tot = [], [], 0
    for pid in pids:
        if cur and tot + size[pid] > ZIP_CAP:
            out.append(cur); cur, tot = [], 0
        cur.append(pid); tot += size[pid]
    return out + [cur]


def main():
    meta = fetch_meta()
    grid = [i for g in POETS for i in g] + AROUND + BURQUE_SOL
    all_ids = ([] if HERO in grid else [HERO]) + grid   # hero may also sit in a mini gallery
    missing = [i for i in all_ids if i not in meta]
    if missing:
        sys.exit(f"Not in Cloudinary folder: {missing}")
    dupes = {i for i in all_ids if all_ids.count(i) > 1}
    if dupes:
        sys.exit(f"Listed twice: {dupes}")
    size = {k: v["bytes"] for k, v in meta.items()}

    def group(name, pids, slug):
        cs = chunk(pids, size)
        return {"name": name, "ids": pids, "downloads": [
            {"ids": c, "url": zip_url(c, f"Def_Poetry_Slam_{slug}" + (f"_Part_{k+1}" if len(cs) > 1 else "")),
             "label": f"Download All ({len(c)})" if len(cs) == 1 else f"Download Part {k+1} ({len(c)})"}
            for k, c in enumerate(cs)]}

    sections = [
        {"label": "", "groups": [group("", g, f"Poet_{k+1}") for k, g in enumerate(POETS)]},
        {"label": "", "groups": [group("", AROUND, "Around_The_Show")]},
        {"label": "Music", "groups": [group("Burque Sol", BURQUE_SOL, "Burque_Sol")]},
    ]
    parts = chunk(all_ids, size)
    dl = [{"ids": p, "url": zip_url(p, f"Def_Poetry_Slam_Part_{k+1}_of_{len(parts)}")} for k, p in enumerate(parts)]
    print("zip parts:", [len(p) for p in parts])
    build(title="Def Poetry Slam | Luz by LJ", page_title="Def Poetry Slam",
          hero_id=HERO, grid_ids=[], download_all_url=dl[0]["url"], out_path=OUT, subdir=False,
          sections=sections, landscape_ids={k for k, v in meta.items() if v["width"] > v["height"]},
          download_parts=dl, mini_galleries=True,
          dims={k: (v["width"], v["height"]) for k, v in meta.items()},
          message=MESSAGE, book_now_url="https://luzbylj.com",
          drive_link=DRIVE, hover_dim=False)


if __name__ == "__main__":
    main()
