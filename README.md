# Automation Projects


This repository contains Python scripts created while learning infrastructure automation, cloud operations, and DevOps practices. The scripts focus on infrastructure management, monitoring, backups, and operational automation tasks.


Most automation scripts interact with AWS services using the `boto3` library.  
The website monitoring utility interacts with Linode services using the `linode_api4` library.

---

## Repository Structure

```text
automation-projects/
│
├── add-env-tags.py
├── cleanup-snapshots.py
├── ec2-status-checks.py
├── eks-status-checks.py
├── monitor-website.py
├── restore-volume.py
|── volume-backups.py
└── README.md
``` 

## Python Automation Scripts Overview

<details>
<summary>ec2-status-checks.py</summary>
<br />

### ec2-status-checks.py

#### Purpose

Monitors the health and operational status of AWS EC2 instances by checking both instance-level and system-level status checks.  

The script continuously polls EC2 instances and displays their current health state at scheduled intervals.

#### Features

- Monitor EC2 instance health status
- Check instance status checks
- Check system status checks
- Display EC2 instance states
- Run automated monitoring every 10 seconds
- Provide real-time console output

#### AWS Services Used

- EC2

#### Requirements

- Configured AWS credentials
- Python packages:
  - `boto3`
  - `schedule`

Install dependencies:

```bash
pip install boto3 schedule
```

Required IAM permissions:

```text
ec2:DescribeInstanceStatus
```

#### Usage

Run the script:

```bash
python3 ec2-status-checks.py
```


#### Notes

- The script checks all EC2 instances in the `p-southeast-2` region.
- Monitoring runs continuously until manually stopped.
- The monitoring interval can be modified in the scheduler configuration:

```python
schedule.every(10).seconds.do(check_instance_status)
```
</details>

******

<details>
<summary>add-env-tags.py</summary>
<br />

### add-env-tags.py

#### Purpose

Automatically applies environment tags to AWS EC2 instances across multiple AWS regions.

The script helps standardize infrastructure tagging by assigning predefined environment values such as `prod` and `dev`.

#### Features

- Automatically discover EC2 instances
- Apply environment tags to EC2 instances
- Support multiple AWS regions
- Use separate tagging configurations per region
- Improve infrastructure organization and standardization

#### AWS Services Used

- EC2

#### Requirements

- Configured AWS credentials
- Python packages:
  - `boto3`

Install dependencies:

```bash
pip install boto3
```

Required IAM permissions:

```text
ec2:DescribeInstances
ec2:CreateTags
```

#### Regions Used

| Region | Environment Tag |
|---|---|
| eu-central-1 | prod |
| eu-west-3 | dev |

#### Usage

Run the script:

```bash
python3 add-env-tags.py
```

#### Notes

- The script automatically tags all EC2 instances in the configured regions.
- Existing tags with the same key may be overwritten.
- Region mappings can be modified directly in the script.
- Environment tag values are fully customizable.

</details>

******

<details>
<summary>eks-status-checks.py</summary>
<br />

### eks-status-checks.py

#### Purpose

Retrieves health and configuration information for AWS EKS clusters.

The script checks cluster status and displays important details such as the cluster endpoint and Kubernetes version.

#### Features

- List EKS clusters
- Check cluster health status
- Display cluster endpoint information
- Display Kubernetes version
- Monitor EKS environments

#### AWS Services Used

- EKS

#### Requirements

- AWS credentials configured
- Python packages:
  - `boto3`

Install dependencies:

```bash
pip install boto3
```

Required IAM permissions:

```text
eks:ListClusters
eks:DescribeCluster
```

#### Usage

Run the script:

```bash
python3 eks-status-checks.py
```

#### Notes

- The script retrieves information for all EKS clusters in the configured region.
- The AWS region can be modified directly in the script.

</details>

******

<details>
<summary>volume-backups.py</summary>
<br />

### volume-backups.py

#### Purpose

Automates the creation of EBS snapshots for EC2 instances tagged as production resources.

The script identifies EC2 instances with the tag `Name=prod`, retrieves their attached EBS volumes, and creates snapshots on a scheduled basis.

#### Features

- Automatically discover production EC2 instances
- Identify attached EBS volumes
- Create EBS snapshots
- Scheduled daily backups
- Automated backup workflow
- Console logging for snapshot operations

#### AWS Services Used

- EC2
- EBS Snapshots

#### Requirements

- Configured AWS credentials
- Python packages:
  - `boto3`
  - `schedule`

Install dependencies:

```bash
pip install boto3 schedule
```

Required IAM permissions:

```text
ec2:DescribeInstances
ec2:DescribeVolumes
ec2:CreateSnapshot
```

#### Usage

Run the script:

```bash
python3 volume-backups.py
```

#### Notes

- The script runs continuously and executes backup jobs once per day.
- Only instances tagged with `Name=prod` are included.
- The backup schedule can be modified here:
```python
schedule.every().day.do(create_volume_snapshots)
```
- The AWS region can be modified directly in the script.

</details>

******

<details>
<summary>cleanup-snapshots.py</summary>
<br />

### cleanup-snapshots.py

#### Purpose

Automatically removes old EBS snapshots to optimize storage usage and reduce AWS infrastructure costs.

The script keeps only the two most recent snapshots for each production volume and deletes older snapshots.

#### Features

- Identify production EBS volumes
- Retrieve associated snapshots
- Sort snapshots by creation date
- Retain the most recent snapshots
- Automatically delete outdated snapshots
- Reduce AWS snapshot storage costs

#### AWS Services Used

- EC2
- EBS Snapshots

#### Requirements

- Configured AWS credentials
- Python packages:
  - `boto3`

Install dependencies:

```bash
pip install boto3
```

Required IAM permissions:

```text
ec2:DescribeVolumes
ec2:DescribeSnapshots
ec2:DeleteSnapshot
```

#### Usage

Run the script:

```bash
python3 cleanup-snapshots.py
```

#### Snapshot Retention Policy

| Action | Value |
|---|---|
| Snapshots retained | 2 most recent snapshots |
| Older snapshots | Automatically deleted |

#### Notes

- The script only processes volumes tagged with `Name=prod`.
- Snapshots are sorted by creation date in descending order.
- Snapshots older than the two most recent are permanently deleted.
- The AWS region can be modified directly in the script.

</details>

******

<details>
<summary>restore-volume.py</summary>
<br />

### restore-volume.py

#### Purpose

Restores an EBS volume from the most recent snapshot and attaches it to a specified EC2 instance.

This script is useful for disaster recovery and rapid volume restoration after data loss or corruption.

#### Features

- Retrieve attached volumes from an EC2 instance
- Find snapshots for the target volume
- Automatically select the most recent snapshot
- Create a new EBS volume from a snapshot
- Wait for volume availability
- Attach the restored volume to EC2 instance
- Automate the recovery workflow

#### AWS Services Used

- EC2
- EBS Snapshots

#### Requirements

- Configured AWS credentials
- Python packages:
  - `boto3`

Install dependencies:

```bash
pip install boto3
```

Required IAM permissions:

```text
ec2:DescribeVolumes
ec2:DescribeSnapshots
ec2:CreateVolume
ec2:AttachVolume
```

#### Configuration

The target EC2 instance is defined directly in the script:

```python
instance_id = "i-0891d0fe02906a732"
```

The Availability Zone is also hardcoded:

```python
AvailabilityZone="ap-southeast-2"
```

#### Usage

Run the script:

```bash
python3 restore-volume.py
```

#### Recovery Flow

| Step | Action |
|---|---|
| 1 | Retrieve volume attached to the instance |
| 2 | Retrieve snapshots for the volume |
| 3 | Select the most recent snapshot |
| 4 | Create a new volume from the snapshot |
| 5 | Wait until the volume becomes available |
| 6 | Attach the restored volume to the EC2 instance |

#### Notes

- The script restores the volume using the latest available snapshot.
- The Availability Zone must match the EC2 instance zone.
- The device name `/dev/xvdb` can be modified depending on OS configuration.

</details>

******

<details>
<summary>monitor-website.py</summary>
<br />

### monitor-website.py

#### Purpose

Monitors a web application hosted on a Linode server and performs automatic recovery actions if the service becomes unavailable.

The script continuously checks application health, sends email notifications, restarts Docker container and reboots the server when necessary.

#### Features

- Perform HTTP health checks for the web application
- Detect application failures automatically
- Send email notifications on downtime
- Restart Docker container remotely via SSH
- Reboot the Linode server if required
- Run automated monitoring every 5 minutes

#### Infrastructure Used

- Linode Virtual Machine
- Docker containerized application
- SMTP (Gmail) for email notifications
- SSH for remote server management

#### Requirements

- Python packages:
  - `requests`
  - `paramiko`
  - `linode_api4`
  - `schedule`
  - `python-dotenv`

Install dependencies:

```bash
pip install requests paramiko linode_api4 schedule python-dotenv
```

#### Environment Variables

The script loads configuration values from a `monitor.env` file.

Required environment variables:

```text
EMAIL_ADD           → sender email address
EMAIL_PWD           → Gmail App Password
LINODE_TKN          → Linode API token
SERVER_IP           → target server IP address
LINODE_INSTANCE_ID  → Linode instance ID
CONTAINER_NAME      → Docker container name
SSH_KEY_PATH        → path to SSH private key
```

#### Usage

Run the script:

```bash
python3 monitor-website.py
```

#### Example Output

```sh
Application is running successfully!
----------------------------------------
Application Down. Fix it!
Sending an email...
Restarting the application...
----------------------------------------
Connection error happened: HTTPConnectionPool(...)
Sending an email...
Rebooting the server...
Restarting the application...
```

#### Monitoring Flow

| Step | Action |
|---|---|
| 1 | Send HTTP request to the application |
| 2 | Check HTTP response status |
| 3 | If status is `200` → application is healthy |
| 4 | If HTTP error occurs → send email notification |
| 5 | Restart Docker container |
| 6 | If the server becomes unreachable → reboot Linode instance |
| 7 | Restart the application container after reboot |

#### Recovery Logic

| Scenario | Action |
|---|---|
| HTTP 200 response | No action required |
| HTTP error (e.g. 500) | Send email + restart container |
| Connection failure | Send email + reboot server + restart container |

#### Notes

- Monitoring runs continuously until manually stopped.
- Recovery actions include both container restart and server reboot depending on failure type.

</details>

******
