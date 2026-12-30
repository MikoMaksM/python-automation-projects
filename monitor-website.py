import os
import time
import smtplib
import requests
import paramiko
import linode_api4
import schedule

EMAIL_ADDRESS      = os.environ.get("EMAIL_ADDRESS")
EMAIL_PASSWORD     = os.environ.get("EMAIL_PASSWORD")
LINODE_TOKEN       = os.environ.get("LINODE_TOKEN")
LINODE_INSTANCE_ID = int(os.environ.get("LINODE_INSTANCE_ID"))

CONTAINER_HOST_IP  = os.environ.get("CONTAINER_HOST_IP")
CONTAINER_SSH_USER = os.environ.get("CONTAINER_SSH_USER")
CONTAINER_SSH_KEY  = os.environ.get("CONTAINER_SSH_KEY")
CONTAINER_NAME     = os.environ.get("CONTAINER_NAME")
CONTAINER_URL      = f"http://{CONTAINER_HOST_IP}:8080/"


def send_notification(message):
    print("Sending email notification...")
    try:
        with smtplib.SMTP("smtp.gmail.com", 587) as smtp:
            smtp.starttls()
            smtp.ehlo()
            smtp.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
            smtp.sendmail(
                EMAIL_ADDRESS,
                EMAIL_ADDRESS,
                f"Subject: SITE DOWN\n{message}",
            )
    except Exception as exc:
        print(f"Email sending failed: {exc}")


def restart_container():
    print("Restarting the container...")
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())

    try:
        ssh.connect(
            hostname=CONTAINER_HOST_IP,
            username=CONTAINER_SSH_USER,
            key_filename=CONTAINER_SSH_KEY,
            timeout=10,
            banner_timeout=10,
            auth_timeout=10,
        )
        _, stdout, _ = ssh.exec_command(f"docker restart {CONTAINER_NAME}")
        print(stdout.readlines())
    finally:
        ssh.close()


def wait_for_server(client, timeout_seconds=300, interval=5):
    deadline = time.monotonic() + timeout_seconds

    while time.monotonic() < deadline:
        server = client.load(linode_api4.Instance, LINODE_INSTANCE_ID)

        if server.status == "running":
            return True

        time.sleep(interval)

    return False


def restart_server_and_container():
    print("Rebooting the Linode server...")
    client = linode_api4.LinodeClient(LINODE_TOKEN)
    server = client.load(linode_api4.Instance, LINODE_INSTANCE_ID)
    server.reboot()

    time.sleep(10)
    print("Waiting for server to come back online...")

    if not wait_for_server(client):
        send_notification("Server did not return to running state after reboot.")
        return

    time.sleep(5)

    try:
        restart_container()
    except Exception as exc:
        print(f"Container restart failed after reboot: {exc}")
        send_notification(
            f"Server recovered but container restart failed: {exc}"
        )


def monitor_application():
    try:
        response = requests.get(CONTAINER_URL, timeout=10)
    except (requests.ConnectionError, requests.Timeout) as exc:
        print(f"Connection error or timeout: {exc}")
        send_notification("Application is not accessible. Rebooting server.")
        restart_server_and_container()
        return
    except requests.RequestException as exc:
        print(f"Request failed without rebooting: {exc}")
        send_notification(f"Website check failed without reboot: {exc}")
        return

    if response.status_code == 200:
        print("Application is running successfully.")
        return

    print(f"Application returned {response.status_code}. Restarting container...")
    send_notification(
        f"Application returned status code {response.status_code}."
    )

    try:
        restart_container()
    except Exception as exc:
        print(f"Container restart failed: {exc}")
        send_notification(f"Container restart failed: {exc}")


schedule.every(5).minutes.do(monitor_application)

while True:
    schedule.run_pending()
    time.sleep(1)
