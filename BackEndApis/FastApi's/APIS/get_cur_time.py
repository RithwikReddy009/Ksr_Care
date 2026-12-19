from datetime import time,date,datetime,timedelta



def get_current_time():
    return datetime.now().time().replace(second=0,microsecond=0)



def get_time_onehour_later():
    return (datetime.now()+timedelta(hours=1)).time().replace(second=0,microsecond=0)