module.exports = {
  apps: [{
    name: 'pdf-splitter',
    script: 'venv/bin/python',
    args: 'main.py',
    cwd: '/home/tenshi/Workspace/tools/homemade/pdf-page-linking-api',
    interpreter: 'none',
    instances: 1,
    autorestart: true,
    watch: false,
    max_memory_restart: '1G',
    env: {
      NODE_ENV: 'production',
      PYTHONPATH: '/home/tenshi/Workspace/tools/homemade/pdf-page-linking-api'
    },
    error_file: './logs/err.log',
    out_file: './logs/out.log',
    log_file: './logs/combined.log',
    time: true
  }]
};