import random,time
def wait_jitter(lo=2,hi=5):
 s=random.uniform(lo,hi)
 time.sleep(s);return round(s,2)
if __name__=="__main__":print("sleep:",wait_jitter(0.1,0.2))
