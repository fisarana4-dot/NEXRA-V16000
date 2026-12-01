from tracekit.sdk.client import Client, result_field
def run_tool(tool, args):
    import subprocess
    return subprocess.run(args, shell=True, capture_output=True, text=True).stdout
with Client().run(agent="nexra-test") as run:
    d = run.decide("call-1", "Bash", "echo hello")
    if d["decision"] == "allow":
        result = run_tool("Bash", "echo hello")
        run.complete("call-1", result=result_field(d.get("send_result"), result))
    else:
        print("refused")
