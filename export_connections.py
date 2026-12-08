"""Export all supplementary journeys for offline route bundling (Playwright/Edge)."""
import argparse,functools,http.server,threading,json
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent
class QuietHandler(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
def main():
 parser=argparse.ArgumentParser();parser.add_argument('output');args=parser.parse_args()
 server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(QuietHandler,directory=str(ROOT)));threading.Thread(target=server.serve_forever,daemon=True).start()
 try:
  with sync_playwright() as p:
   browser=p.chromium.launch(headless=True,channel='msedge');page=browser.new_page();page.goto(f'http://127.0.0.1:{server.server_port}',wait_until='domcontentloaded');page.wait_for_function('typeof connectionJourneys!=="undefined" && typeof trips!=="undefined"')
   legs=page.evaluate('connectionJourneys().filter(t=>t.draw!==false)');Path(args.output).write_text(json.dumps(legs,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(page.evaluate('()=>({connections:connectionJourneys().length,inferred:connectionJourneys().filter(t=>t.inferred).length,unresolvedAirports:unresolvedAirports(),unresolvedTransfers:unresolvedTransfers()})'),ensure_ascii=False));browser.close()
 finally:server.shutdown()
if __name__=='__main__':main()
