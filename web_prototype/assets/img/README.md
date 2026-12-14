# Drawing images (prepared by A9)

Source: `data/raw/nextml/cartoons/<cartoon>.jpg` in the repo (read-only; local raw data, never committed). Converted from grayscale (mode L) to RGB, resized with Lanczos, saved as progressive optimised JPEG with PIL in the `ada` env. Script: scratchpad `resize.py` (not in W).

`cartoon` = NextML image number (= file name). `official` = the magazine contest number, from the `UNIFORM` mapping in `src/data/nextml.py` (differs from the file number for 644-659). Caption data for some cartoons come from a later snapshot file (e.g. cartoon 656 uses `657_lil-KLUCB.csv`); the images here are always the cartoon's own image file.

Alt text and plain descriptions: `descriptions.json`.

## Story images (max 720 px wide, JPEG q80)

| File | Cartoon | Official contest | Caption file | Pixels | KB | Role |
|---|---|---|---|---|---|---|
| `cartoon_636.jpg` | 636 | 636 | `636_lil-KLUCB.csv` | 720x617 | 156.8 | running device / hero (scene 1, 3, 9) |
| `cartoon_635.jpg` | 635 | 635 | `635_lil-KLUCB.csv` | 720x706 | 62.3 | image-fit example (scene 6; P3 notebook fig. 07) |
| `cartoon_643.jpg` | 643 | 643 | `644_lil-KLUCB.csv` | 720x546 | 44.4 | game candidate |
| `cartoon_646.jpg` | 646 | 645 | `647_lil-KLUCB.csv` | 720x514 | 31.7 | game candidate |
| `cartoon_655.jpg` | 655 | 654 | `656_lil-KLUCB.csv` | 720x548 | 72.3 | game candidate |
| `cartoon_640.jpg` | 640 | 640 | `640_lil-KLUCB.csv` | 720x461 | 33.6 | game candidate |

Subtotal: 401.0 KB.

## All 22 uniform drawings (`uniform/`, max 480 px wide, JPEG q75)

| File | Cartoon | Official contest | Caption file | Pixels | KB |
|---|---|---|---|---|---|
| `uniform/635.jpg` | 635 | 635 | `635_lil-KLUCB.csv` | 480x471 | 30.0 |
| `uniform/636.jpg` | 636 | 636 | `636_lil-KLUCB.csv` | 480x412 | 65.9 |
| `uniform/637.jpg` | 637 | 637 | `637_lil-KLUCB.csv` | 480x366 | 33.5 |
| `uniform/638.jpg` | 638 | 638 | `638_lil-KLUCB.csv` | 480x356 | 27.0 |
| `uniform/639.jpg` | 639 | 639 | `639_lil-KLUCB.csv` | 480x434 | 20.5 |
| `uniform/640.jpg` | 640 | 640 | `640_lil-KLUCB.csv` | 480x307 | 16.4 |
| `uniform/641.jpg` | 641 | 641 | `641_lil-KLUCB.csv` | 480x335 | 27.8 |
| `uniform/642.jpg` | 642 | 642 | `642_lil-KLUCB.csv` | 480x367 | 25.7 |
| `uniform/643.jpg` | 643 | 643 | `644_lil-KLUCB.csv` | 480x364 | 22.1 |
| `uniform/645.jpg` | 645 | 644 | `645_lil-KLUCB.csv` | 480x326 | 38.0 |
| `uniform/646.jpg` | 646 | 645 | `647_lil-KLUCB.csv` | 480x342 | 15.6 |
| `uniform/648.jpg` | 648 | 647 | `648_lil-KLUCB.csv` | 480x422 | 31.7 |
| `uniform/649.jpg` | 649 | 648 | `649_lil-KLUCB.csv` | 480x328 | 24.2 |
| `uniform/650.jpg` | 650 | 649 | `650_lil-KLUCB.csv` | 480x344 | 28.6 |
| `uniform/651.jpg` | 651 | 650 | `651_lil-KLUCB.csv` | 480x457 | 30.7 |
| `uniform/652.jpg` | 652 | 651 | `652_lil-KLUCB.csv` | 480x281 | 18.5 |
| `uniform/653.jpg` | 653 | 652 | `653_lil-KLUCB.csv` | 480x483 | 38.7 |
| `uniform/654.jpg` | 654 | 653 | `654_lil-KLUCB.csv` | 480x480 | 22.1 |
| `uniform/655.jpg` | 655 | 654 | `656_lil-KLUCB.csv` | 480x366 | 30.4 |
| `uniform/656.jpg` | 656 | 655 | `657_lil-KLUCB.csv` | 480x379 | 37.5 |
| `uniform/658.jpg` | 658 | 657 | `658_lil-KLUCB.csv` | 480x371 | 33.1 |
| `uniform/659.jpg` | 659 | 658 | `659_lil-KLUCB.csv` | 480x317 | 20.4 |

Subtotal: 638.4 KB. Grand total (both sets): 1039.4 KB.

Note: these drawings are the magazine's published artwork (artist signatures visible). Credit them as contest drawings from the NextML caption-contest dataset; do not restyle them as branding.
