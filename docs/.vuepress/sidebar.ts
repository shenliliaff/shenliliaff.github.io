import { sidebar } from "vuepress-theme-hope";
import { blogPosts } from "./data/blog-posts.js";

// 图标：https://theme-hope.vuejs.press/zh/guide/interface/icon.html#%E8%AE%BE%E7%BD%AE%E5%9B%BE%E6%A0%87
// https://fontawesome.com/search?m=free&o=r
//
// 侧边栏结构（2026-11-18 第二次调整）：
//   最外层顺序：AI热点 → AI科技博客 → 听点东西 → 笔记
//   博客文章保留「月 → 日历周（周一至周日）」两级折叠，跨月的周在相邻两月各出现一次。
//   文章清单由 scripts/prepare-blog.mjs 生成，已按「date 降序 → writtenAt 降序」排好，
//   这里保持原顺序输出，不要再交给 sidebarSorter 重排。

const pad = (n: number) => String(n).padStart(2, "0");

/** 取某天所在日历周的周一与周日 */
const weekOf = (year: number, month: number, day: number) => {
  const dt = new Date(year, month - 1, day);
  const offset = (dt.getDay() + 6) % 7; // 周一 = 0
  const monday = new Date(dt);
  monday.setDate(dt.getDate() - offset);
  const sunday = new Date(monday);
  sunday.setDate(monday.getDate() + 6);
  return { monday, sunday };
};

interface WeekBucket {
  key: string;
  range: string;
  items: { text: string; link: string }[];
}

interface MonthBucket {
  label: string;
  weeks: Map<string, WeekBucket>;
}

/** 按「月 → 日历周」把文章清单分组，月与周都按时间降序（最新在上） */
const buildBlogGroups = () => {
  const months = new Map<string, MonthBucket>();

  blogPosts.forEach((post) => {
    const [year, month, day] = post.date.split("-").map(Number);
    const monthKey = `${year}-${pad(month)}`;

    let bucket = months.get(monthKey);
    if (!bucket) {
      bucket = { label: `${year} 年 ${month} 月`, weeks: new Map() };
      months.set(monthKey, bucket);
    }

    const { monday, sunday } = weekOf(year, month, day);
    const weekKey = `${monday.getFullYear()}-${pad(monday.getMonth() + 1)}-${pad(monday.getDate())}`;

    let week = bucket.weeks.get(weekKey);
    if (!week) {
      week = {
        key: weekKey,
        range: `${pad(monday.getMonth() + 1)}-${pad(monday.getDate())} ~ ${pad(sunday.getMonth() + 1)}-${pad(sunday.getDate())}`,
        items: [],
      };
      bucket.weeks.set(weekKey, week);
    }

    week.items.push({ text: `${post.date} ${post.title}`, link: post.url });
  });

  const monthKeys = [...months.keys()].sort().reverse();

  return monthKeys.map((monthKey, monthIndex) => {
    const bucket = months.get(monthKey)!;
    const ascWeeks = [...bucket.weeks.keys()].sort();
    const descWeeks = [...ascWeeks].reverse();

    return {
      text: bucket.label,
      collapsible: true,
      // 只默认展开最新的月份，其余收起，避免侧边栏过长
      expanded: monthIndex === 0,
      children: descWeeks.map((weekKey, weekIndex) => {
        const week = bucket.weeks.get(weekKey)!;
        const no = ascWeeks.indexOf(weekKey) + 1;
        return {
          text: `第 ${no} 周 ${week.range}`,
          collapsible: true,
          // 每个月的第一周默认展开：月份收起时其子项不渲染，所以不会拉长侧边栏
          expanded: weekIndex === 0,
          children: week.items,
        };
      }),
    };
  });
};

export default sidebar({
  "": [
    {
      text: "AI热点",
      icon: "fa6-solid:fire",
      prefix: "/hot/",
      collapsible: true,
      children: "structure",
    },
    {
      text: "AI科技博客",
      icon: "fa6-solid:blog",
      collapsible: true,
      children: [
        { text: "全部文章", link: "/blog/" },
        ...buildBlogGroups(),
      ],
    },
    {
      text: "听点东西",
      icon: "fa6-solid:music",
      collapsible: true,
      expanded: true,
      children: [
        { text: "全部", link: "/music/" },
        { text: "深夜的低保真", link: "/music/night-synth.html" },
      ],
    },
    {
      text: "笔记",
      icon: "fa6-solid:book-open",
      prefix: "/notes/",
      collapsible: true,
      children: "structure",
    },
    {
      text: "课程",
      icon: "fa6-solid:graduation-cap",
      link: "/course/",
      collapsible: true,
      children: [
        {
          text: "01 · AI 氪金避坑与平替账本",
          link: "/course/01-ai-spending-guide/",
          prefix: "/course/01-ai-spending-guide/",
          collapsible: true,
          expanded: true,
          children: [
            { text: "第 1 讲 · 20 美元/月会员值不值", link: "01-worth-20-dollars.md" },
            { text: "第 2 讲 · 低价 API 与中转站黑幕", link: "02-cheap-api-scam-and-safe-calls.md" },
            { text: "第 3 讲 · 官方免费工具清单", link: "03-free-official-tools-on-phone.md" },
          ],
        },
        {
          text: "02 · 一个人的 AI 编辑部",
          link: "/course/02-solo-ai-newsroom/",
          prefix: "/course/02-solo-ai-newsroom/",
          collapsible: true,
          expanded: true,
          children: [
            { text: "第 1 讲 · 搭建全球一手信源雷达", link: "01-first-hand-source-radar.md" },
            { text: "第 2 讲 · 四级信源核查指令模板", link: "02-four-tier-fact-checking.md" },
            { text: "第 3 讲 · 洗掉 AI 报告腔改写规范", link: "03-anti-ai-tone-writing.md" },
          ],
        },
        {
          text: "03 · 自动化短视频流水线",
          link: "/course/03-automated-video-pipeline/",
          prefix: "/course/03-automated-video-pipeline/",
          collapsible: true,
          expanded: true,
          children: [
            { text: "第 1 讲 · 为什么改用代码渲染", link: "01-why-code-renders-video.md" },
            { text: "第 2 讲 · 呼吸停顿与暖声母带配音", link: "02-humanized-tts-and-warm-mastering.md" },
            { text: "第 3 讲 · 毫秒对轨与字幕时间轴", link: "03-millisecond-caption-sync-and-srt.md" },
          ],
        },
      ],
    },
  ],
});
