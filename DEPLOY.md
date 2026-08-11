# 🚀 云部署指南

将体重控制助手部署到公网，让手机和电脑在任何地方都能访问。

---

## 方案：Render 免费云平台

**免费额度**：750 小时/月（够全天运行），512MB 内存，自动 HTTPS

**效果**：部署后得到一个 `https://你的应用名.onrender.com` 地址，手机电脑都能访问。

---

## 第一步：创建 GitHub 仓库

1. 打开 https://github.com 注册/登录账号
2. 点击右上角 `+` → `New repository`
3. Repository name 填 `weight-control`
4. 选择 **Public**（公开）
5. **不要**勾选任何初始化选项（README 等都不选）
6. 点击 `Create repository`
7. 创建后，GitHub 会显示一段命令，复制其中类似这样的三行：

```bash
git remote add origin https://github.com/你的用户名/weight-control.git
git branch -M main
git push -u origin main
```

---

## 第二步：推送代码到 GitHub

在 **本项目目录**（`weight_control/`）下打开终端，依次执行：

```bash
# 1. 添加远程仓库（替换成你的地址）
git remote add origin https://github.com/你的用户名/weight-control.git

# 2. 切换到 main 分支
git branch -M main

# 3. 推送到 GitHub
git push -u origin main
```

---

## 第三步：部署到 Render

1. 打开 https://render.com 用 GitHub 账号注册/登录
2. 点击 Dashboard 右上角 `New` → `Web Service`
3. 点击 `Connect account` 连接你的 GitHub
4. 在仓库列表中找到 `weight-control`，点击 `Connect`
5. 配置页面中，确认以下设置：
   - **Name**: weight-control（或任意名字）
   - **Runtime**: Python 3
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn main:app --host 0.0.0.0 --port $PORT`
   - **Plan**: Free
6. 点击底部 `Create Web Service`
7. 等待 2-3 分钟，构建完成后页面顶部会显示绿色 `Live` 标记
8. 你的公网地址就是：`https://weight-control-xxxx.onrender.com`

---

## 第四步：开始使用

在手机或电脑浏览器打开 Render 给你的地址，即可使用。

首次使用记得：
- 点击右上角 ⚙️ 设置身高和目标体重
- 开始记录每日饮食和运动

---

## 注意事项

- 免费版 15 分钟无访问会自动休眠，下次访问需要等待 30-60 秒唤醒
- 数据保存在云端，不会丢失
- 后续修改代码只需 `git push`，Render 会自动重新部署
