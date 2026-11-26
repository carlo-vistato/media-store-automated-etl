import time
import schedule
from src.main import run_pipeline


def esegui_job():
    try:
        run_pipeline()
    except Exception as e:
        print(f"[ERRORE SCHEDULER] Esecuzione fallita : {e}")


# Esegue la pipeline ogni ora
schedule.every().hour.at(":00").do(esegui_job)


print("Scheduler avviato In attesa dell'orario...")
while True:
    schedule.run_pending()
    time.sleep(30)