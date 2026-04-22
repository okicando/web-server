# 网页文件分享服务器

这是一个简单的网页服务器，允许你上传HTML文件并通过公网链接分享给客户。

## 访问地址

- 公网IP: `&lt;服务器IP&gt;`
- 端口: `80`
- 主页: http://&lt;服务器IP&gt;:80/
- 上传目录: http://&lt;服务器IP&gt;:80/uploads/

## 使用方法

### 1. 网页上传
1. 访问 http://&lt;服务器IP&gt;:80/
2. 选择要上传的文件（支持HTML、CSS、JS、图片等）
3. 点击"上传"按钮
4. 上传成功后，页面会显示文件的访问链接
5. 将链接分享给客户即可

### 2. 通过SCP远程上传（命令行）
如果你有SSH访问权限，可以使用SCP命令上传文件：

```bash
scp your-file.html root@&lt;服务器IP&gt;:/root/web-server/uploads/
```

上传后，文件将自动出现在文件列表中，访问地址为：
```
http://&lt;服务器IP&gt;:80/uploads/your-file.html
```

### 3. 通过SFTP上传
使用任何SFTP客户端连接到服务器，将文件上传到 `/root/web-server/uploads/` 目录。

## 服务器管理

### 启动服务器
```bash
cd /root/web-server
nohup python3 app.py > server.log 2>&1 &
```

### 停止服务器
```bash
pkill -f "python3 app.py"
```

### 查看日志
```bash
tail -f /root/web-server/server.log
```

### 设置开机自启动（systemd服务）
1. 创建服务文件：
```bash
sudo tee /etc/systemd/system/web-file-server.service << EOF
[Unit]
Description=Web File Sharing Server
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/root/web-server
ExecStart=/usr/bin/python3 /root/web-server/app.py
Restart=on-failure
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF
```

2. 启用并启动服务：
```bash
sudo systemctl daemon-reload
sudo systemctl enable web-file-server
sudo systemctl start web-file-server
```

## 防火墙配置

确保云服务器的安全组/防火墙允许TCP端口 `80` 的入站流量。

如果需要使用标准HTTP端口（80），可以修改 `app.py` 中的端口号，然后：
1. 使用 `setcap 'cap_net_bind_service=+ep' /usr/bin/python3` 允许Python绑定1024以下端口
2. 或将端口改为80并以root身份运行（不推荐）

## 文件类型支持

支持的文件扩展名：html, htm, css, js, png, jpg, jpeg, gif, txt, pdf

最大文件大小：16 MB

## 注意事项

- 这是一个开发服务器，不适合高并发生产环境
- 上传的文件会保留在服务器上，请定期清理不需要的文件
- 建议为重要文件设置访问权限控制（当前版本无访问控制）
- 服务器重启后需要重新启动（或配置为systemd服务自启动）

## 目录结构

```
/root/web-server/
├── app.py              # Flask应用主程序
├── uploads/            # 上传文件存储目录
├── server.log          # 服务器日志
└── README.md           # 本说明文件
```

## 故障排除

1. **无法访问页面**：检查防火墙安全组规则，确保80端口开放
2. **上传失败**：检查文件大小和类型是否符合要求
3. **服务器停止运行**：查看 `server.log` 日志文件
4. **文件无法访问**：确认文件已上传到 `uploads/` 目录，并且文件名没有特殊字符