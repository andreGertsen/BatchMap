from zoautil_py import jobs
from zoautil_py import datasets
from zoautil_py.zoau_io import zopen
from http.server import BaseHTTPRequestHandler, HTTPServer
import socketserver
import time
import json

job_result = jobs.submit("Z*****.JCL(RUNWELL)")
print(job_result.job_id)
print(job_result.owner)

active = True
while active:
    status = job_result.status
    if status != "AC":
        active = False
        
    job_result.refresh()
    time.sleep(2)

print(status)
print(job_result.return_code)

rc = {
    "0000": "The z/OS XML parser service was successful.",
    "0004": "The z/OS XML parser service has partial success.",
    "0008": "Processing failed. Returned data areas and parms valid."
}
try:
    print(rc[job_result.return_code])
    rc_explained = rc[job_result.return_code]
except KeyError:
    print("not found")
    httpd.serve_forever()

prefix = "Z78589"

steps = []
current_step = None

with zopen(f"//'{prefix}.JCL(RUNWELL)'", "r", "cp1047") as record_stream:
    for record in record_stream:
        print(record)

        if "EXEC" in record:
            parts = record.strip().split()
            step_name = parts[0].replace("//", "")

            current_step = {
                "step_name": step_name,
                "datasets": []
            }
            steps.append(current_step)

        elif "DD" in record and "DSN=" in record:
            parts = record.strip().split()
            dataset_name = parts[0].replace("//", "")

            if current_step is not None:
                current_step["datasets"].append(dataset_name)

            
    

final_result = {
    "job-id": job_result.job_id,
    "job-owner": job_result.owner,
    "job-status": job_result.status,
    "return-code": job_result.return_code,
    "rc-explained": rc_explained,
    "steps":steps
    }

                

class MyHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/":
            self.send_response(200)
            self.send_header("Content-type","text/html")
            self.end_headers()

            with open("index.html", "r", encoding="latin-1") as f:
                html = f.read()

            html = html.replace("{{job_id}}", json.dumps(final_result["job-id"]))
            html = html.replace("{{job_owner}}", json.dumps(final_result["job-owner"]))
            html = html.replace("{{job_status}}", json.dumps(final_result["job-status"]))
            html = html.replace("{{return_code}}", json.dumps(final_result["return-code"]))
            html = html.replace("{{explain_return_code}}", json.dumps(final_result["rc-explained"]))
            html = html.replace("{{steps}}", json.dumps(final_result["steps"]))
            
            self.wfile.write(html.encode())
                       
httpd = HTTPServer(("localhost", 0), MyHandler)
port = httpd.server_address[1]
print(f"Server korer pa http://localhost {port}")
httpd.serve_forever()
