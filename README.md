# Bayesian Platform

基于贝叶斯网络的复杂系统态势感知软件。本仓库分阶段迁移已有 SC 项目，提交记录从迁移开始计算。原有 Java 算法由算法组提供，接入时保留来源说明。

## 本地启动

当前版本只检查前端与后端的连接，不需要数据库和算法服务。使用 Python 3.12 和 Node.js 24，在仓库根目录分别打开两个终端。

后端

~~~powershell
python -m pip install -r backend/requirements.txt
python -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 18201
~~~

前端

~~~powershell
cd frontend
npm ci
npm run dev -- --host 127.0.0.1 --port 18202
~~~

访问 http://127.0.0.1:18202/ ，页面应显示“已连接”。关闭后端后点击“重新检测”，应提示连接失败。重新启动后端再试一次即可恢复。
