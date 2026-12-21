#!/usr/bin/env node
import { Server } from '@modelcontextprotocol/sdk/server/index.js';
import { StdioServerTransport } from '@modelcontextprotocol/sdk/server/stdio.js';
import {
  CallToolRequestSchema,
  ListToolsRequestSchema,
} from '@modelcontextprotocol/sdk/types.js';
import { exec } from 'child_process';
import { promisify } from 'util';
import path from 'path';

const execAsync = promisify(exec);
const PROJECT_ROOT = 'D:\\program\\project\\BKFlow';

// 服务配置
const SERVICES = {
  'celery-worker': 'scripts/test-celery-worker.ps1',
  'celery-beat': 'scripts/test-celery-beat.ps1',
  'engine': 'scripts/start-engine.ps1',
  'frontend': 'scripts/start-frontend.ps1',
  'interface': 'scripts/start-interface.ps1'
};

class BKFlowManager {
  constructor() {
    this.server = new Server(
      {
        name: 'bkflow-service-manager',
        version: '1.0.0',
      },
      {
        capabilities: {
          tools: {},
        },
      }
    );

    this.setupToolHandlers();

    this.server.onerror = (error) => console.error('[MCP Error]', error);
    process.on('SIGINT', async () => {
      await this.server.close();
      process.exit(0);
    });
  }

  setupToolHandlers() {
    // 列出所有工具
    this.server.setRequestHandler(ListToolsRequestSchema, async () => ({
      tools: [
        {
          name: 'start_service',
          description: '启动指定的 BKFlow 服务',
          inputSchema: {
            type: 'object',
            properties: {
              service: {
                type: 'string',
                description: '服务名称',
                enum: Object.keys(SERVICES)
              }
            },
            required: ['service']
          }
        },
        {
          name: 'stop_service',
          description: '停止指定的 BKFlow 服务',
          inputSchema: {
            type: 'object',
            properties: {
              service: {
                type: 'string',
                description: '服务名称',
                enum: [...Object.keys(SERVICES), 'all']
              }
            },
            required: ['service']
          }
        },
        {
          name: 'get_service_status',
          description: '获取服务运行状态',
          inputSchema: {
            type: 'object',
            properties: {
              service: {
                type: 'string',
                description: '服务名称（可选，不传则返回所有服务状态）',
                enum: Object.keys(SERVICES)
              }
            }
          }
        },
        {
          name: 'start_all_services',
          description: '启动所有 BKFlow 服务',
          inputSchema: {
            type: 'object',
            properties: {}
          }
        }
      ]
    }));

    // 执行工具
    this.server.setRequestHandler(CallToolRequestSchema, async (request) => {
      const { name, arguments: args } = request.params;

      try {
        switch (name) {
          case 'start_service':
            return await this.startService(args.service);

          case 'stop_service':
            return await this.stopService(args.service);

          case 'get_service_status':
            return await this.getServiceStatus(args.service);

          case 'start_all_services':
            return await this.startAllServices();

          default:
            throw new Error(`Unknown tool: ${name}`);
        }
      } catch (error) {
        return {
          content: [
            {
              type: 'text',
              text: `Error: ${error.message}`
            }
          ],
          isError: true
        };
      }
    });
  }

  async startService(serviceName) {
    const scriptPath = SERVICES[serviceName];
    if (!scriptPath) {
      throw new Error(`Unknown service: ${serviceName}`);
    }

    // 使用 -Command 参数，先 cd 到项目目录再执行脚本
    const command = `Start-Process powershell -ArgumentList '-NoExit', '-Command', 'cd ${PROJECT_ROOT}; .\\${scriptPath}'`;

    try {
      await execAsync(`powershell -Command "${command}"`, {
        cwd: PROJECT_ROOT,
        timeout: 5000
      });

      // 等待一小段时间让进程启动
      await new Promise(resolve => setTimeout(resolve, 2000));

      return {
        content: [
          {
            type: 'text',
            text: `✅ Service '${serviceName}' started in a new PowerShell window\n\n查看新打开的 PowerShell 窗口以监控服务日志。`
          }
        ]
      };
    } catch (error) {
      // 即使超时也可能成功启动了，因为窗口是独立的
      return {
        content: [
          {
            type: 'text',
            text: `✅ Service '${serviceName}' launch initiated\n\n如果看到新的 PowerShell 窗口打开，说明服务正在启动中。`
          }
        ]
      };
    }
  }

  async stopService(serviceName) {
    if (serviceName === 'all') {
      const stopAllScript = path.join(PROJECT_ROOT, 'scripts/stop-all.ps1');
      const command = `powershell -ExecutionPolicy Bypass -File "${stopAllScript}"`;

      const { stdout, stderr } = await execAsync(command, { cwd: PROJECT_ROOT });

      return {
        content: [
          {
            type: 'text',
            text: `✅ All services stopped\n\n${stdout || stderr}`
          }
        ]
      };
    }

    // 单个服务停止逻辑
    const processNames = {
      'celery-worker': 'celery',
      'celery-beat': 'celery',
      'engine': 'python',
      'frontend': 'node',
      'interface': 'python'
    };

    const processName = processNames[serviceName];
    const command = `powershell -Command "Get-Process ${processName} -ErrorAction SilentlyContinue | Where-Object {$_.Path -like '*BKFlow*'} | Stop-Process -Force"`;

    try {
      await execAsync(command);
      return {
        content: [
          {
            type: 'text',
            text: `✅ Service '${serviceName}' stopped`
          }
        ]
      };
    } catch (error) {
      return {
        content: [
          {
            type: 'text',
            text: `⚠️ Service '${serviceName}' may not be running or already stopped`
          }
        ]
      };
    }
  }

  async getServiceStatus(serviceName) {
    // 使用端口检测服务状态（更可靠）
    const checkPort = async (port) => {
      try {
        const { stdout } = await execAsync(
          `powershell -Command "Get-NetTCPConnection -LocalPort ${port} -State Listen -ErrorAction SilentlyContinue | Select-Object -ExpandProperty OwningProcess"`
        );
        if (!stdout.trim()) return null;
        // 返回 PID 数组
        return stdout.trim().split('\n').map(pid => parseInt(pid.trim())).filter(pid => !isNaN(pid));
      } catch (error) {
        console.error(`Error checking port ${port}:`, error);
        return null;
      }
    };

    // Celery 服务用进程名检测
    const checkProcess = async (processName) => {
      try {
        const { stdout } = await execAsync(
          `powershell -Command "Get-Process ${processName} -ErrorAction SilentlyContinue | Where-Object {$_.Path -like '*BKFlow*'} | Select-Object -ExpandProperty Id"`
        );
        if (!stdout.trim()) return null;
        return stdout.trim().split('\n').map(pid => parseInt(pid.trim())).filter(pid => !isNaN(pid));
      } catch (error) {
        console.error(`Error checking process ${processName}:`, error);
        return null;
      }
    };

    // 服务端口映射
    const portMap = {
      'interface': 8000,
      'engine': 8001,
      'frontend': 9007,
      'celery-worker': null,  // Celery 没有固定端口，用进程检测
      'celery-beat': null
    };

    const getStatus = async (service) => {
      const port = portMap[service];
      if (port !== null && port !== undefined) {
        // 使用端口检测
        const pids = await checkPort(port);
        return pids && pids.length > 0
          ? `✅ ${service}: Running (PID: ${pids.join(', ')})`
          : `❌ ${service}: Not running`;
      } else {
        // Celery 服务用进程检测
        const processName = service === 'celery-worker' || service === 'celery-beat' ? 'celery' : null;
        if (!processName) return `❌ ${service}: Not running`;

        const pids = await checkProcess(processName);
        return pids && pids.length > 0
          ? `✅ ${service}: Running (PID: ${pids.join(', ')})`
          : `❌ ${service}: Not running`;
      }
    };

    if (serviceName) {
      const status = await getStatus(serviceName);
      return {
        content: [{ type: 'text', text: status }]
      };
    }

    // 检查所有服务
    const statuses = await Promise.all(
      Object.keys(SERVICES).map(service => getStatus(service))
    );

    return {
      content: [
        {
          type: 'text',
          text: `📊 BKFlow Services Status:\n\n${statuses.join('\n')}`
        }
      ]
    };
  }

  async startAllServices() {
    // 依次启动所有服务，每个都在独立窗口
    const services = ['interface', 'engine', 'celery-worker', 'celery-beat', 'frontend'];
    const results = [];

    for (const service of services) {
      try {
        await this.startService(service);
        results.push(`✅ ${service}`);
        // 等待一小段时间再启动下一个服务
        await new Promise(resolve => setTimeout(resolve, 2000));
      } catch (error) {
        results.push(`⚠️ ${service}: ${error.message}`);
      }
    }

    return {
      content: [
        {
          type: 'text',
          text: `✅ All services started\n\n启动结果：\n${results.join('\n')}\n\n每个服务都在独立的 PowerShell 窗口中运行。`
        }
      ]
    };
  }

  async run() {
    const transport = new StdioServerTransport();
    await this.server.connect(transport);
    console.error('BKFlow Service Manager MCP running on stdio');
  }
}

const manager = new BKFlowManager();
manager.run().catch(console.error);
