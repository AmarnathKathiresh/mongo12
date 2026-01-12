import pymongo
from pymongo import MongoClient
from pprint import pprint
import pandas as pd
from pandas import DataFrame
import json
import numpy as np
from datetime import datetime

# Mongo connection
myclient = pymongo.MongoClient("mongodb://localhost:27017/")
mydb = myclient["repo"]
mydb2 = myclient["master_repo"]

mycol2 = mydb2["master_collection"]
mycol = mydb["golden_repo"]
mycol1 = mydb["guid_repo"]

cur = mycol1.find()
list_cur = list(cur)

# Before unmerge operation
guid_df = pd.DataFrame(list_cur)
print(guid_df)

# -------------------- get file path --------------------
def getfilepath():
    a = mycol2.find({}, {'domain_id': 1, 'IBUCKETPATH': 1})
    path = []
    for data in a:
        c = data['IBUCKETPATH']
        path.append(str(c))

    path1 = ' '.join(map(str, path))
    return path1

a = getfilepath()

# -------------------- input id --------------------
def inputid(a):
    input_df = pd.read_csv(a)
    print(input_df)

    a = input_df['guid'].tolist()
    print(a)

    golden_df = pd.DataFrame(list_cur)
    print(golden_df)

    b = golden_df['GUID'].tolist()
    print(b)

    # datatype fix only
    c = [str(x) for x in b]

    merge_guid = []
    for i in a:
        if str(i) in c:
            print('Matched records with GR which needs to be unmerged', i)
            merge_guid.append(str(i))
        else:
            print('Records which does not match', i)

    print(type(merge_guid))
    print(merge_guid)
    return merge_guid

res = inputid(a)

# -------------------- class --------------------
class unmerge:
    def __init__(self, id):
        self.id = id

    # add unmerge flag in golden_repo
    def unmerge_golden(self):
        for item in self.id:
            filter, update = {"GUID": item}, {"$set": {"unmerge": "yes"}}
            mycol.update_many(filter, update)
            print("Unmerged Record {} Updated in Mongodb".format(item))

    # remove consolidation indicator
    def unmerge_remove_ind_guid(self):
        for item in self.id:
            filter, update = {"GUID": item}, {'$unset': {'Consolidation_Ind': ""}}
            mycol1.update_many(filter, update)
            print("Removed the consolidation indicator of {}".format(item))

    # update OLDGUID
    def unmerge_guidrepo_update_oldguid(self):
        for item in self.id:
            filter, update = {"GUID": item}, {"$set": {"OLDGUID": item}}
            mycol1.update_many(filter, update)
            print("Updated oldguid {} in Mongodb".format(item))

    # empty GUID
    def unmerge_empty_guid(self):
        for item in self.id:
            filter, update = {"GUID": item}, {"$set": {"GUID": None}}
            mycol1.update_many(filter, update)
            print("Removed the oldguid {} and Updated in Mongodb".format(item))

# -------------------- main --------------------
def main():
    b = unmerge(res)
    b.unmerge_golden()
    b.unmerge_remove_ind_guid()
    b.unmerge_guidrepo_update_oldguid()
    b.unmerge_empty_guid()

main()
