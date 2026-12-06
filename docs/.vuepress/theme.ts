import { hopeTheme } from "vuepress-theme-hope";
import navbar from "./navbar.js";
import sidebar from "./sidebar.js";

export default hopeTheme(
  {
    // 主题选项：https://theme-hope.vuejs.press/zh/config/theme/layout.html
    hostname: "https://ai.upcloudtech.cn",
    author: {
      name: "shenliliaff",
      url: "https://github.com/shenliliaff",
    },

    favicon: "/fengskb-icon.svg",
    logo: "/fengskb-icon.svg",

    // 网站文章的版权声明
    license: "CC BY-NC-ND 4.0",

    // copyright 默认为 Copyright © <作者>
    copyright: `
  Copyright © 2026-present fengsKB
  `,
    displayFooter: true,
    // 页脚，支持使用 HTMLString 以显示备案信息等
    // footer: `CC BY-NC-ND 4.0 Licensed`,

    // 是否全局启用路径导航
    breadcrumb: false,

    // 页面元数据：贡献者，最后修改时间，编辑链接
    contributors: false,
    lastUpdated: true,
    editLink: false,

    // 深色模式配置
    darkmode: "switch",
    // 全屏按钮
    fullscreen: true,

    // 默认为 GitHub. 同时也可以是一个完整的 URL
    repo: "shenliliaff/shenliliaff.github.io",
    // 自定义仓库链接文字。默认从 `repo` 中自动推断为 "GitHub" / "GitLab" / "Gitee" / "Bitbucket" 其中之一，或是 "Source"。
    repoLabel: "GitHub",
    // 是否在导航栏内显示仓库链接，默认为 `true`
    repoDisplay: true,
    // 文档存放路径
    docsDir: "docs",

    // navbar
    navbar: navbar,
    // 导航栏布局
    navbarLayout: {
      start: ["Brand"],
      center: ["Links"],
      end: ["SocialLink", "Repo", "Outlook", "Search"],
    },
    // 是否在向下滚动时自动隐藏导航栏
    // navbarAutoHide: "always",

    // sidebar
    sidebar: sidebar,
    // 侧边栏排序规则：README 置顶，其余按 frontmatter 的 date 降序（最新文章在最上）
    // 说明：date-desc 会按日期自动排序，因此各文章无需再手工维护 order 字段
    sidebarSorter: ["readme", "date-desc"],

    // 页面布局 Frontmatter 配置：https://theme-hope.vuejs.press/zh/config/frontmatter/layout.html#pageinfo
    pageInfo: ["Category", "Tag", "Word", "ReadingTime", "PageView"],

    // 主题功能选项：https://theme-hope.vuejs.press/zh/config/theme/feature.html
    blog: {
      articleInfo: ["Date", "PageView", "Category", "Tag", "ReadingTime"],
      name: "fengsKB",
      description: "个人知识库",
      intro: "/intro.html",
      medias: {
        GitHub: "https://github.com/shenliliaff",
        RSS: "/rss.xml",
      },
    },

    // 隐藏打印按钮
    // print: false,

    // 注：/course/ 线上定位为免费引流课程（仅公开前三讲，第 4 讲起由 .gitignore 排除不推远端），不设站点加密

    markdown: {
      mermaid: true,
      align: true, // 启用自定义对齐
      attrs: true, // 使用特殊标记为 Markdown 元素添加属性
      mark: true, // 使用 == == 进行标记，注意两边需要有空格
      // spoiler: true, // 使用 !! !! 标记剧透剧透文字，注意两边需要有空格
      sup: true, // 上下角标
      sub: true,
      include: true, // 导入文件
      footnote: true, // 页脚格式支持
      tasklist: true, // 启用任务列表格式支持，您可以传递一个对象来配置任务列表
      component: true, // 使用 component 代码块来在 Markdown 中添加组件，YAML 和 JSON 的数据格式均受支持
      figure: true, // 启用 figure
      imgLazyload: true, // 启用图片懒加载
      // imgMark: true, // 启用图片标记
      imgSize: true, // 启用图片大小
      hint: true, // 启用提示容器，默认启用
      alert: true, // 启用 GFM 警告
    },

    plugins: {
      blog: true,

      // 设置为 { global: true, disableCopy: false } 则在复制 100 字符以上时显示版权，设置为 { global: true, disableCopy: true } 则是禁用复制
      //copyright: { global: true, disableCopy: false },

      icon: {
        // https://theme-hope.vuejs.press/zh/guide/interface/icon.html
        // 公用 CDN 在部分浏览器中可能无法正确显示图标。2024.07 开始，uBlock Origin 将拦截公有 CDN 的 js 请求。
        // https://icon-sets.iconify.design/
        assets: "iconify",
      },

      // 评论系统：Waline（匿名 + 昵称/邮箱选填 + GitHub 登录）
      // 架构、部署与使用说明见根目录 README.md
      comment: {
        provider: "Waline",
        serverURL: "https://waline.upcloudtech.cn",
        // 登录模式：enable = 允许登录（也允许匿名）
        login: "enable",
        // 访客需要填写的信息：昵称必填，邮箱、网址选填
        meta: ["nick", "mail", "link"],
        requiredMeta: ["nick"],
        // 每条评论字数上限（原 500 偏小，长评论写不下）
        wordLimit: 2000,
        // 每页评论条数
        pageSize: 10,
        // 关闭 GIF 搜索：Waline 的该功能走 api.giphy.com，国内直连不通，
        // 点开只有空白。要发动图请用「图片」按钮直接上传文件。
        search: false,
        // 表情包本地托管。Waline 默认从 unpkg.com 拉 GIF，国内经常超时导致表情全部裂图，
        // 资源在 docs/.vuepress/public/vendor/emojis/，来源 @waline/emojis@1.4.0
        emoji: [
          "/vendor/emojis/tw-emoji",
          "/vendor/emojis/bilibili",
          "/vendor/emojis/alus",
          "/vendor/emojis/weibo",
          "/vendor/emojis/tieba",
        ],
      },

      // 组件库
      components: {
        components: ["Badge", "BiliBili", "VidStack"],
      },

      // Algolia 全文搜索：需要自己设置爬虫并生成下方配置，如不会自己设置，启用下方本地搜索
      /* 
      docsearch: {
        indexName: "<INDEX_NAME>",
        appId: "<APP_ID>",
        apiKey: "<API_KEY>",
      },
      */

      // 本地搜索，和上方二选一
      slimsearch: {
        // 索引全部内容
        indexContent: true,
        hotReload: true,
      },

      feed: {
        atom: true,
        json: true,
        rss: true,
        count: 10,
        sorter: (a, b) => Number(b.frontmatter.date) - Number(a.frontmatter.date),
      },
    },
    // 开发模式下是否启动热更新，显示所有更改并重新渲染
    hotReload: true,
  },
  { custom: true }
);
