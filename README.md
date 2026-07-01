<table>
	<thead>
    	<tr>
      		<th style="text-align:center">English</th>
      		<th style="text-align:center"><a href="README_ja.md">日本語</a></th>
    	</tr>
  	</thead>
</table>

# MVMUX (MoVe-to-tMUX)
This script moves a Python process running outside tmux into a tmux session owned by the same user.

## Introduction
In the laboratory computing environment, if a user has not created a tmux session, a Python process running outside tmux cannot be moved into a tmux session. As a result, if you accidentally start a long-running computation outside tmux, you cannot close the terminal until the computation finishes and must wait for it to complete.
This script makes it possible to move a Python process running outside tmux into a tmux session owned by the same user.

## Usage
1. You must ask an administrator to permit the execution of mvmux. If you want to move a process into tmux, contact the computing support staff. When doing so, provide **an overview of the process you want to move into tmux and the hostname of the machine (for example, vmlserver01)**.
2. Once permission has been granted, run one of the following commands.
  - To run from the NAS:
  ```bash
  python3 /mnt/vmlqnap02/mvmux/mvmux.py
  ```
  - To copy it locally and run it:
  ```bash
  cp -r /mnt/vmlqnap02/mvmux {DESTINATION_PATH} && \
  cd {DESTINATION_PATH} && \
  python3 ./mvmux.py
  ```
3. When you run mvmux.py, a list of Python processes running outside tmux is displayed. Select the process you want to move from the list. Use the arrow keys to move and press Enter to select.
4. The selected process can be moved into a tmux session owned by the same user. Information about the process to be moved is displayed. If everything looks correct, enter `y` and press Enter.
5. After the move is complete, you will be moved to the tmux session. Confirm that the target process is running inside tmux.

### Notes
- This script is intended to move a Python process running outside tmux into a tmux session owned by the same user. It cannot move a Python process running outside tmux into another user's tmux session.
- For security reasons, this script can move a Python process running outside tmux into a tmux session owned by the same user only while an administrator has enabled script execution. If the administrator disables the script execution permission, you will no longer be able to move a Python process running outside tmux into a tmux session owned by the same user.
- When moving an already-running process into tmux, the process may be forcibly terminated depending on what it is doing. Use this script at your own risk, and only after understanding that the process you move may be forcibly terminated.
- The tmux session running the moved process is created with the name `mvmux-{PID}`. `{PID}` is the process ID of the process that was moved.
- You can terminate the tmux session running the moved process with the `tmux kill-session -t mvmux-{PID}` command. If you do not know the `PID`, use the `tmux ls` command to check the list of active tmux sessions.
