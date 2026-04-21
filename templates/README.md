# GitHub Actions CI 模板

> Auto-Dev Team 质量门禁第二道防线

## 模板列表

| 文件 | 适用项目 | 说明 |
|------|---------|------|
| `github-actions-ci.yml` | 前端 (Vue/React/TS) | lint + type-check + test + build |
| `github-actions-ci-backend.yml` | 后端 (Java/Maven) | compile + test + security-scan + build |

## 使用方式

### 方式1：手动复制

```bash
# 前端项目
cp auto-dev/templates/github-actions-ci.yml .github/workflows/ci.yml

# 后端项目
cp auto-dev/templates/github-actions-ci-backend.yml .github/workflows/ci.yml
```

### 方式2：使用 auto-dev 工具生成

```bash
# 自动检测项目类型并生成 CI
python auto-dev/scripts/generate_ci.py

# 指定项目类型
python auto-dev/scripts/generate_ci.py --type frontend
python auto-dev/scripts/generate_ci.py --type backend
```

## CI 流程说明

### 前端项目质量门禁

```
push / PR
    │
    ├─── quality-gate ─── lint ──── type-check
    │                                       │
    │                              ┌────────┴────────┐
    │                         通过               失败 → 阻止
    │
    ├─── test ─── npm run test:run
    │                        │
    │               ┌────────┴────────┐
    │           通过               失败 → 阻止
    │
    └─── build ─── npm run build
                    │
           ┌────────┴────────┐
        通过               失败 → 阻止
```

### 后端项目质量门禁

```
push / PR
    │
    ├─── compile ─── mvn clean compile
    │                          │
    │                 ┌────────┴────────┐
    │              通过            失败 → 阻止
    │
    ├─── test ─── mvn test
    │                        │
    │               ┌────────┴────────┐
    │           通过               失败 → 阻止
    │
    ├─── security-scan ─── mvn dependency:analyze
    │                                      │
    │                             ┌────────┴────────┐
    │                         通过              失败 → 警告
    │
    └─── build ─── mvn clean package
                    │
           ┌────────┴────────┐
        通过               失败 → 阻止
```

## 为什么需要 CI 作为第二道防线？

1. **本地 Hook 可被跳过**：`git commit --no-verify` 可以跳过 pre-commit hook
2. **工具版本不一致**：本地和 CI 的 Node.js/Java 版本可能不同
3. **强制质量门禁**：CI 中的检查不可绕过

## 自定义配置

可根据项目需要修改以下内容：

```yaml
# 修改 Node.js 版本
node-version: '20'  # 改为 '18', '16' 等

# 修改 Java 版本
java-version: '17'  # 改为 '11', '21' 等

# 修改缓存策略
cache: 'npm'  # 改为 'yarn', 'pnpm' 等
cache: 'maven'  # 改为 'gradle' 等
```

## 相关文件

- `auto-dev/skills/quality-gate-skill.md` - 质量门禁规范
- `auto-dev/scripts/quality_gate.py` - 质量门禁脚本
