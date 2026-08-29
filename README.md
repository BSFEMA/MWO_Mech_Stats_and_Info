# MWO_Mech_Stats_and_Info

## Application
LMWO - Mech Info

## Author
BSFEMA (https://github.com/BSFEMA)

## Purpose
For MWO - Mechwarrior Online Legends, login (https://mwomercs.com/) and provide basic statistics on how many mechs you have, which mechs you are missing, list duplicate mechs, and list which mechs have started to be skilled, but not fully skilled.

I created this script because I was really wanting to get a list of the mechs that were started, but not fully skilled out.  I was also wanting to know which mechs I had duplicates of.  I wanted to do more, like figure out which mechs had what warhorns on them, but that information can't be retrieved (as far as I know).

I also added some basic statistics on how many of the total variants I had as well as the statistics on how many of the mechs, not counting special versions like (P),(C),(I),(S),(G),(L),(LGD),(O),(TSP),(R),(CS),etc. versions of them (e.g. "STK-WU" and "STK-WU(LGD)" count as the same mech), I had.

# Versions and Requirements
There are 2 versions:
    
* MWO.py - This is a terminal or command line version only.
  * Requirements: requests
* MWO_GUI.py - This is a GUI version using GTK 3.0.
  * Requirements: PyGObject (gi), requests

Note:  Both versions produce the same results/output.

# Command Line Parameters
Both scripts *can* take 2 parameters:
    
* username - This is your email address on https://mwomercs.com/
* password - This is the password for your account

Note:  These can also be hard coded into the "**MWO_Email**" and "**MWO_Password**" variables towards the top of the script so that you don't have to keep typing them out.

# Example Output

Note:  This is a slightly trimmed down version of my current mechs.
```
========================================================
Starting!  =  2026-08-28 17:50:42.563289
========================================================
All Individual Mech Variants:
Total = 1283
Owned = 798
Not Owned = 485
Percent Owned = 62.2%
========================================================
Non-Special Mech Variants (P),(C),(I),(S),(G),(L),(LGD),(O),(TSP),(R),(CS),etc.:
Total = 802
Owned = 671
Not Owned = 131
Percent Owned = 83.67%
========================================================
Duplicate Mechs:
   Light: ADR-W = 2
   ...
   Assault: DWF-C = 2
========================================================
Missing Mech Variants:
   Light: ADR-B
   ...
   Assault: ZEU-9S
========================================================
Mechs with Skill Points 1-90:
Total Mechs:  806
Fully Skilled Mechs:  304 = 37.72%
Partially Skilled Mechs:  22 = 2.73%
   Light: COU-BA - 55
   ...
   Assault: DWF-B(S) - 41
Not Skilled Mechs:  480 = 59.55%
========================================================
Done!  =  2026-08-28 18:05:31.451551  =  888.89 seconds or 14.81 minutes
========================================================
```
