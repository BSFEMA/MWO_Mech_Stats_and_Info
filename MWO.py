#!/usr/bin/env python3
"""
Application:  MWO - Mech Info
Author:  BSFEMA
Note:  I would appreciate it if you kept my attribution as the original author in any fork or remix that is made.
Purpose:  For MWO - Mechwarrior Online Legends, login (https://mwomercs.com/) and provide basic statistics on how many mechs you have, which mechs you are missing, list duplicate mechs, and list which mechs have started to be skilled, but not fully skilled.
Requires:  requests
"""

import sys
import requests
import json
import time
import datetime

MWO_Email = ""   # Enter your https://mwomercs.com/ email address here if you don't want to have to keep entering it manually.
MWO_Password = ""   # Enter your https://mwomercs.com/ password here if you don't want to have to keep entering it manually.

def login_and_process_mechs():
    header_info = {'User-Agent': 'python-requests/2.31.0', 'Accept': '*/*', 'Connection': 'keep-alive', 'Referer': "https://mwomercs.com/login?return=%2Fprofile"}
    with requests.Session() as session:
        session.headers.update(header_info)
        # Get _token
        r = session.get('https://mwomercs.com/login', headers=header_info)
        token = str(r.content)
        token =token.split("<input type=\"hidden\" name=\"_token\" value=\"")
        token = token[1]
        token = token.split("\"")
        token = token[0]
        payload = {'_token': token, 'return': "/profile", 'email': MWO_Email, 'password': MWO_Password}
        r = session.post("https://mwomercs.com/login", data=payload)
        # print(response.text)
        if r.status_code == 200:
            # print("Successfully sent login request!")
            # GET ACCOUNT INFO
            r = session.get('https://mwomercs.com/mech-collection/data', headers=header_info)
            mechs = r.json()
            # Walk through the mechs and make the "display_name" uppercasem, because "HLF-a(P)" exists.  (Thanks PGI)
            for mech in mechs['collection']:
                for chassis in mech['variants']:
                    mech['variants'][chassis]['display_name'] = mech['variants'][chassis]['display_name'].upper()
            # Fix known data inconistancies  (Thanks PGI)
            mechs['collection'][6]['variants']['3803']['name'] = mechs['collection'][6]['variants']['3803']['display_name']  # change 'fle-16-c' to 'FLE-W-C'
            ###
            All_Mechs = {}
            owned_mechs = {}
            variant_classes = {}
            # Build list of variants to weight classes for easier lookup later
            for mech in mechs['collection']:
                for variant in mech['variants']:
                    variant_classes[mech['variants'][variant]['display_name']] = mech['class']
                    # Also include non special versions
                    variant_classes[mech['variants'][variant]['display_name'].split("(")[0]] = mech['class']
            print("All Individual Mech Variants:")
            print("Total = " + str(mechs['totals']['total']))
            print("Owned = " + str(mechs['totals']['owned']))
            print("Not Owned = " + str(int(mechs['totals']['total']) - int(mechs['totals']['owned'])))
            print("Percent Owned = " + str(round(int(mechs['totals']['owned']) / int(mechs['totals']['total']) * 100, 2)) + "%")
            # print("========================================================")
            # print("Getting list of owned mechs")
            for mech in mechs['collection']:
                for variant in mech['variants']:
                    temp_name = mech['variants'][variant]['display_name']
                    if temp_name in owned_mechs:
                        owned_mechs[temp_name][0] = owned_mechs[temp_name][0] + 1
                    else:
                        if mech['variants'][variant]['owned'] == True:
                            owned_mechs[temp_name] = [1, mech['variants'][variant]['mech_ids']]
            print("========================================================")
            print("Non-Special Mech Variants (P),(C),(I),(S),(G),(L),(LGD),(O),(TSP),(R),(CS),etc.:")
            for mech in mechs['collection']:
                for variant in mech['variants']:
                    if "(" in mech['variants'][variant]['display_name']:
                        temp_name = mech['variants'][variant]['display_name'].split("(")[0]
                    else:
                        temp_name = mech['variants'][variant]['display_name']
                    if temp_name in All_Mechs:
                        All_Mechs[temp_name] = All_Mechs[temp_name]
                    else:
                        All_Mechs[temp_name] = 0
                    if mech['variants'][variant]['owned'] == True:
                        All_Mechs[temp_name] = All_Mechs[temp_name] + 1
            Total_Count = 0
            Total_Owned = 0
            for item in All_Mechs:
                Total_Count = Total_Count + 1
                if All_Mechs[item] > 0:
                    Total_Owned = Total_Owned + 1
            print("Total = " + str(Total_Count))
            print("Owned = " + str(Total_Owned))
            print("Not Owned = " + str(int(Total_Count) - int(Total_Owned)))
            print("Percent Owned = " + str(round(int(Total_Owned) / int(Total_Count) * 100, 2)) + "%")
            print("========================================================")
            # Duplicate_Mechs
            Duplicate_Mechs = {}
            Duplicate_Mech_Count = 0
            print("Duplicate Mechs:")
            for item in owned_mechs:
                if len(owned_mechs[item][1])>1:
                    Duplicate_Mechs[item] = owned_mechs[item][1]
                    Duplicate_Mech_Count += 1
            for item in Duplicate_Mechs:
                print("   " + variant_classes[item] + ": " + str(item) + " = " + str(len(Duplicate_Mechs[item])))
            print("========================================================")
            # Missing variants
            print("Missing Mech Variants:")
            for item in All_Mechs:
                if All_Mechs[item] == 0:
                    print("   " + variant_classes[item] + ": " + str(item))
            print("========================================================")
            # Skill Points
            print("Mechs with Skill Points 1-90:")
            Fully_Skilled = []
            Partially_Skilled = []
            Not_Skilled = []
            total_skilled = 0
            progress_count = 0
            for item in owned_mechs:
                for element in owned_mechs[item][1]:
                    progress_count += 1
                    # This 1 second pause is needed otherwise it would http error out for too many calls
                    # There isn't anything in the http headers that specifies a rate limit, but the 1 second pause seems to work
                    time.sleep(1)
                    r = session.get('https://mwomercs.com/mech-collection/data/stats?mid[0]=' + str(element) + '&', headers=header_info)
                    temp = r.json()
                    if int(temp['mechs'][0]['skills']['NumEquippedSkillNodes']) == 91:
                        Fully_Skilled.append([temp['mechs'][0]['name'], temp['mechs'][0]['skills']['NumEquippedSkillNodes'], element])
                        total_skilled=total_skilled + 1
                    elif int(temp['mechs'][0]['skills']['NumEquippedSkillNodes']) > 0:
                        # Partially_Skilled.append([temp['mechs'][0]['name'], temp['mechs'][0]['skills']['NumEquippedSkillNodes'], element])
                        Partially_Skilled.append([item, temp['mechs'][0]['skills']['NumEquippedSkillNodes'], element])
                        total_skilled=total_skilled + 1
                    else:
                        Not_Skilled.append([temp['mechs'][0]['name'], temp['mechs'][0]['skills']['NumEquippedSkillNodes'], element])
                        # Partially_Skilled.append([item, temp['mechs'][0]['skills']['NumEquippedSkillNodes'], element])
                        total_skilled = total_skilled + 1
                    # Progress bar (to give an estimate of how ling this will take), but only works in debug mode?
                    print("                                                \r" + "Processing Skills:  %.2f%%  " % (progress_count / (Duplicate_Mech_Count + mechs['totals']['owned']) * 100) + str(item), end="\r", flush=True)
            ###########################
            print("Total Mechs:  " + str(total_skilled))
            print("Fully Skilled Mechs:  " + str(len(Fully_Skilled)) + " = " + str(round((len(Fully_Skilled)/total_skilled)*100,2)) + "%")
            print("Partially Skilled Mechs:  " + str(len(Partially_Skilled)) + " = " + str(round((len(Partially_Skilled)/total_skilled)*100,2)) + "%")
            for partial in Partially_Skilled:
                print("   " + variant_classes[partial[0]] + ": " + str(partial[0]) + " - " + str(partial[1]))
            print("Not Skilled Mechs:  " + str(len(Not_Skilled)) + " = " + str(round((len(Not_Skilled)/total_skilled)*100,2)) + "%")


def main():
    start = datetime.datetime.now()
    print("========================================================")
    print("Starting!  =  " + str(start))
    print("========================================================")
    login_and_process_mechs()
    finish = datetime.datetime.now()
    difference = finish - start
    print("========================================================")
    print("Done!  =  " + str(finish) + "  =  " + str(round(difference.total_seconds(), 2)) + " seconds or " + str(round(difference.total_seconds() / 60, 2)) + " minutes")
    print("========================================================")


if __name__ == "__main__":
    # You can pass commandline parameters for your https://mwomercs.com/ email address and password (it does require both to work)
    if MWO_Email == "" or MWO_Password == "":
        if len(sys.argv) == 3:
            if "@" in str(sys.argv[1]):
                MWO_Email = str(sys.argv[1])
                MWO_Password = str(sys.argv[2])
    main()
