# paper-data

Derived data, scripts and records behind the results of the paper, one directory per study; each
directory has its own README or findings file.

## Paths

Scripts find files of this repository relative to their own location. What is outside it, such as a
solids4foam source tree, a build or a run directory, is passed in an environment variable that is
named at the top of the script.

Logs, tables and notes record the paths of the original runs with these placeholders:

| Placeholder | Meaning |
|---|---|
| `$HOME` | home directory of the user who made the run |
| `$SCRATCH` | scratch directory on the UCD Sonic cluster |
| `$PROJECT`, `$PROJECT2` | project directories on MeluXina |
| `$OPENFOAM` | volume that holds the OpenFOAM user directories on a workstation |
| `$RAID` | data disk of a workstation |

The placeholders differ from machine to machine, and most of the directories are not archived.
