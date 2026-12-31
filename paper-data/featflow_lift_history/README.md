# Per-period lift amplitude of the published Featflow histories

Source: the "Reference Values" page of the Featflow FSI benchmark (TU Dortmund),
<https://wwwold.mathematik.tu-dortmund.de/~featflow/en/benchmarks/cfdbenchmarking/fsi_benchmark/fsi_reference.html>,
read on 31 December 2026. It links one history per unsteady problem:

| File | Problem | Level, time step | Interval | sha256 |
|---|---|---|---|---|
| `media/fsi/data/fsi3/0p00025/ref_fsi3.point` | FSI3 | 4, 0.00025 s | 5-6.442 s | `c428bc3f...` |
| `media/fsi/data/fsi2/0p0005/ref_fsi2.point` | FSI2 | 4, 0.0005 s | 10-14.62 s | `d4e192f5...` |

No history of levels 2 and 3 is linked there, so the drift can be examined on level 4 only. The
downloaded files are not copied here.

    python3 lift_per_period.py ref_fsi3.point fsi3_level4_dt0p00025.csv
    python3 lift_per_period.py ref_fsi2.point fsi2_level4_dt0p0005.csv

A period runs between upward crossings of the mean of u_y; amplitude = (max - min)/2 of the lift on
cylinder and flag.

FSI3: 157.74, 154.84, 153.09, 153.82, 153.77, 153.72 and 153.53 N/m. The amplitude falls by 2.9%
over the first two periods, and over the last four it falls by 0.2% (153.82 to 153.53 N/m).
Featflow's tabulated amplitudes on levels 2, 3 and 4 are 146.00, 149.91 and 153.91 N/m, 2.7% per
level.
FSI2: after the first period the amplitude stays within 0.7%, and over the last four within 0.2%.
