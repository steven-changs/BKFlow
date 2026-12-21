import { exec } from 'child_process';
import { promisify } from 'util';

const execAsync = promisify(exec);

async function testPortCheck() {
  try {
    const { stdout, stderr } = await execAsync(
      `powershell -Command "Get-NetTCPConnection -LocalPort 9007 -State Listen -ErrorAction SilentlyContinue | Select-Object -ExpandProperty OwningProcess"`
    );
    console.log('stdout:', stdout);
    console.log('stdout trimmed:', stdout.trim());
    console.log('stderr:', stderr);

    if (!stdout.trim()) {
      console.log('Result: NULL (empty output)');
      return null;
    }

    const pids = stdout.trim().split('\n').map(pid => parseInt(pid.trim())).filter(pid => !isNaN(pid));
    console.log('PIDs:', pids);
    return pids;
  } catch (error) {
    console.error('Error:', error);
    return null;
  }
}

testPortCheck();
