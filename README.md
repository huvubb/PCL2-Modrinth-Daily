# PCL2-Modrinth-Daily

PCL2 联网主页：Modrinth 热门 Mod / 资源包 / 光影推荐榜。

由 GitHub Action 每 6 小时自动拉取 api.modrinth.com 数据并重新生成主页 XAML，无需手动维护。

## 使用

PCL2 → 设置 → 个性化 → 主页 → 联网主页地址，填入：

```
https://raw.githubusercontent.com/huvubb/PCL2-Modrinth-Daily/main/Custom.xaml
```

## 主页内容

- **Mod 热门榜**：总下载量前 8 的 Mod（Fabric API、Sodium、Iris…）
- **资源包热门榜**：前 6
- **光影热门榜**：前 5
- **快捷入口**：一键打开 Modrinth / 浏览分区

条目点击直达对应 Modrinth 页面；webp 图标自动兜底为内置方块图，避免 WPF 渲染失败。

## 反馈

使用中遇到问题请到 [Issues](https://github.com/huvubb/PCL2-Modrinth-Daily/issues) 反馈。
