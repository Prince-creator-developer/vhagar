Problem 1: Store Files in S3 and Their Details in DynamoDB
Step-by-Step Execution (AWS Console)
Create S3 Bucket & Upload 2 Files
Open S3 → Create bucket → Name: certs-1bg24cs133 (keep default ACLs/Block Public Access enabled; pre-signed URLs still work!).
Open certs-1bg24cs133 → Upload → Add 2 files (e.g., cert1.pdf, cert2.pdf) → Upload.
Create DynamoDB Table
Open DynamoDB → Create table.
Table name: Certificates
Partition key: USN (String)
Sort key: CertId (String)
Click Create table.
Add Two Items
Open Certificates → Explore table items → Create item:
Item 1: USN = "1BG24CS133", CertId = "C01", Title = "AWS Cloud Foundations", FileName = "cert1.pdf"
Item 2: USN = "1BG24CS133", CertId = "C02", Title = "Docker Workshop", FileName = "cert2.pdf"
Query by USN
In Explore table items → choose Query (not Scan).
Enter USN (Partition key) = 1BG24CS133 → Run → both items appear.
Generate Pre-Signed URL & Open in Browser
Go to S3 → certs-1bg24cs133 → select cert1.pdf → Object actions → Share with a presigned URL → set duration (e.g., 5 minutes) → Create presigned URL → paste into a new browser tab.
(CLI equivalent: aws s3 presign s3://certs-1bg24cs133/cert1.pdf --expires-in 300)

Exam Tip: A pre-signed URL grants temporary access to a private S3 object without making the bucket public.

Problem 2: Automatic Website Deployment with CodePipeline
Step-by-Step Execution
Configure S3 Static Website Bucket
Create bucket cicd-1bg24cs133.
Under Permissions → Block public access, click Edit, uncheck Block all public access, and save (confirm).
Under Properties → Static website hosting → Enable → Index document: index.html → Save. Copy the Bucket website endpoint URL.
Under Permissions → Bucket policy → paste:
json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "PublicReadGetObject",
      "Effect": "Allow",
      "Principal": "*",
      "Action": "s3:GetObject",
      "Resource": "arn:aws:s3:::cicd-1bg24cs133/*"
    }
  ]
}
Create CodeCommit Repository & index.html (Version 1)
Open CodeCommit → Create repository → Name: dept-site.
Click Create file (in main branch), filename: index.html:
html
<!DOCTYPE html>
<html>
  <body><h1>Department Portal - Version 1</h1></body>
</html>
Fill Author/Email + commit message "Initial Version 1" → Commit changes.
Create CodePipeline
Open CodePipeline → Create pipeline (Name: dept-site-pipeline, New service role).
Source stage: Provider = AWS CodeCommit, Repository = dept-site, Branch = main, Detection = Amazon CloudWatch Events (or CodePipeline default).
Build stage: Click Skip build stage.
Deploy stage: Provider = Amazon S3, Bucket = cicd-1bg24cs133, CHECK Extract file before deploy (critical!).
Click Create pipeline → wait for green Succeeded on Source & Deploy → open S3 Website Endpoint URL (shows Version 1).
Trigger Auto-Deployment (Version 2)
In CodeCommit dept-site → open index.html → Edit → change Version 1 to Version 2 → Commit changes.
Pipeline triggers automatically → refresh S3 Website URL → shows Version 2.

Common Pitfall: Forgetting Extract file before deploy uploads a compressed artifact file instead of extracting index.html, causing a 404 Not Found on the website URL.

Problem 3: Store Student Results Using Lambda and DynamoDB
Step-by-Step Execution
Create DynamoDB Table
Table name: Results | Partition key: USN (String).
Create Python Lambda & Grant DynamoDB Permission
Open Lambda → Create function → Author from scratch → Name: StoreStudentResult → Runtime: Python 3.12.
Permissions Fix (Critical!): Go to Configuration → Permissions → click the Execution Role name (opens IAM) → Add permissions → Attach policies → attach AmazonDynamoDBFullAccess (or an inline dynamodb:PutItem policy on Results).
Paste this code in lambda_function.py and click Deploy:
python
import boto3
dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table("Results")
def lambda_handler(event, context):
    usn = event["USN"]
    name = event["name"]
    marks = int(event["marks"])
    result = "PASS" if marks >= 40 else "FAIL"
    item = {
        "USN": usn,
        "Name": name,
        "Marks": marks,
        "Result": result,
    }
    table.put_item(Item=item)
    return {
        "statusCode": 200,
        "message": "Record saved successfully",
        "record": item,
    }
Run 3 Test Events (Click Test → Create new event):
Event 1 (Pass): {"USN": "1BG24CS133", "name": "Prince Kumar", "marks": 85}
Event 2 (Boundary Pass): {"USN": "1BG24CS186", "name": "Yash Sharma", "marks": 40}
Event 3 (Fail): {"USN": "1BG24CS099", "name": "Arjun", "marks": 28}
Verify in DynamoDB
Open Results → Explore table items → Run Scan → all 3 items with PASS/FAIL are visible.

Common Pitfalls: (1) Testing without clicking Deploy after editing code. (2) Forgetting the IAM DynamoDB policy (AccessDeniedException).

Problem 4: Git Version Control Commands

Run these sequentially in terminal / Git Bash (replace <REMOTE_URL> with your GitHub/CodeCommit repo URL — or use a local bare remote git init --bare ../remote.git if testing offline):

bash
# 1. Create repository cia-git and make two commits
mkdir cia-git
cd cia-git
git init -b main
echo "First file" > file1.txt
git add file1.txt
git commit -m "First commit"
echo "Second file" > file2.txt
git add file2.txt
git commit -m "Second commit"
# 2. Push to remote and clone into folder 'copy'
git remote add origin <REMOTE_URL>
git push -u origin main
cd ..
git clone <REMOTE_URL> copy
# 3. Commit and push in 'copy', then fetch + pull in 'cia-git'
cd copy
echo "Added from copy" > copy_file.txt
git add copy_file.txt
git commit -m "Commit from copy"
git push origin main
cd ../cia-git
git fetch origin
git log --oneline origin/main   # shows fetched remote commit before merging
git pull origin main
# 4. Create branch 'test', checkout, commit, switch back to main
git branch test
git checkout test
echo "Test branch work" > branch_file.txt
git add branch_file.txt
git commit -m "Commit on test branch"
git checkout main
# 5. Make a wrong commit, undo with reset --hard HEAD~1, delete 'test' branch
echo "Mistake" > wrong.txt
git add wrong.txt
git commit -m "Wrong commit"
git log --oneline               # show wrong commit exists
git reset --hard HEAD~1
git log --oneline               # wrong commit & wrong.txt are gone
git branch -D test              # -D force-deletes unmerged branch

Exam Tip: Know why -D is used in Step 5: since test was never merged into main, git branch -d test will refuse, whereas git branch -D test deletes it cleanly. Also know fetch downloads remote metadata/commits without modifying your working branch, while pull = fetch + merge.

Problem 5: Build and Run a Docker Image

Create app.py (uses Python's built-in http.server so zero pip install delays occur during the exam):

python
from http.server import BaseHTTPRequestHandler, HTTPServer
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-type", "text/html")
        self.end_headers()
        self.wfile.write(b"<h1>Hello from Docker - 1BG24CS133</h1>")
if __name__ == "__main__":
    server = HTTPServer(("0.0.0.0", 8080), Handler)
    print("Server running on port 8080...")
    server.serve_forever()

(If your lab requires Flask, bind with app.run(host="0.0.0.0", port=8080) — never 127.0.0.1, otherwise -p 8080:8080 from the host browser won't reach it!)

Create Dockerfile (no file extension):

dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY app.py .
EXPOSE 8080
CMD ["python", "app.py"]

Build, Run, Verify, and Clean Up:

bash
# Build image (note the trailing dot '.')
docker build -t hello-1bg24cs133:1.0 .
# Run detached container mapping host 8080 -> container 8080
docker run -d -p 8080:8080 --name cia-web hello-1bg24cs133:1.0
# Open http://localhost:8080 in browser
# Show images and running containers
docker images
docker ps
# Stop and remove container
docker stop cia-web
docker rm cia-web
docker ps -a   # confirm removed
Quick Viva Cheat-Sheet
Topic	Common Viva Question	Crisp Answer
S3	Why must S3 bucket names be lowercase & unique?	S3 bucket names map into global DNS subdomains across all AWS accounts.
S3	What is a Pre-Signed URL?	A time-limited signed URL granting temporary GET/PUT access to a private S3 object using the signer's IAM credentials.
DynamoDB	Difference between Query and Scan?	Query searches efficiently by Partition Key (and optional Sort Key); Scan reads every item in the entire table (slower/costlier).
CodePipeline	Why check Extract file before deploy?	CodePipeline zips source artifacts between stages; S3 Deploy needs extraction so index.html lands uncompressed at the bucket root.
Lambda	What is the event parameter?	A JSON/dict payload passed to lambda_handler by the caller or trigger (API Gateway, Test Event, S3, etc.).
Git	git fetch vs git pull?	fetch updates remote-tracking refs (origin/main) safely without touching local files; pull runs fetch + merge into the current branch.
Git	reset --soft vs reset --hard?	--soft moves HEAD keeping staged changes; --hard moves HEAD and discards staging and working directory changes.
Docker	EXPOSE vs -p 8080:8080?	EXPOSE documents the container's listening port; -p host:container actually publishes and maps the port to the host machine.
Docker	Why bind app to 0.0.0.0 instead of localhost?	Inside a container, 127.0.0.1 only accepts loopback traffic inside the container namespace, blocking host port-forwarding.

#pcpc67022
