# WildHaven — 观鸟生活方式品牌站 交接文档

## 项目概述

**品牌:** WildHaven  
**Slogan:** Bring Birds Home — Create A Sanctuary For Backyard Birds  
**定位:** 美国本土庭院生态生活方式品牌（非宠物用品店）  
**公司:** WildHaven LLC, Denver, Colorado 80202  
**退换货:** 7天  
**税率:** Colorado 7.72%  

## 技术栈

- **前端:** 纯静态HTML/CSS/JS（无框架）
- **字体:** Fraunces (标题) + Inter (正文) + Cormorant (引语) — Google Fonts
- **设计风格:** 自然沉浸风 (Immersive Nature)
- **后端接口:** api.js 预留，`baseURL: '/api/v1'`，当前用本地 products.json
- **产品数据:** data/products.json (103个产品，真实Shopify商品图)
- **图片:** 本地下载 + Shopify CDN直链，零重复

## 文件结构

```
web22/
├── index.html              # 首页（9屏沉浸式）
├── shop.html               # 商城列表（Grid + 侧栏筛选）
├── product.html            # 商品详情（图廊 + Why This Matters + 规格）
├── cart.html               # 购物车
├── checkout.html           # 结账
├── login.html              # 登录
├── register.html           # 注册
├── account.html            # 用户中心
├── learn.html              # 教育内容列表
├── article.html            # 文章详情
├── about.html              # 关于品牌
├── contact.html            # 联系我们
├── policies/
│   ├── shipping.html       # 运输政策
│   ├── returns.html        # 退货政策（7天）
│   ├── privacy.html        # 隐私政策（CCPA + 科州 + Do Not Sell）
│   ├── terms.html          # 服务条款
│   ├── refund.html         # 退款政策
│   ├── faq.html            # FAQ（手风琴）
│   ├── cookie.html         # Cookie政策
│   ├── accessibility.html  # 无障碍声明（ADA + WCAG 2.1）
│   └── warranty.html       # 保修政策（1年标准 + 延长保修）
├── assets/
│   ├── css/
│   │   ├── main.css        # 主样式（43KB）— 配色/字体/全部组件
│   │   ├── animations.css  # 动画（8.3KB）— 视差/季节/粒子/鸟飞
│   │   └── responsive.css  # 响应式（4.3KB）
│   ├── js/
│   │   ├── api.js          # 后端接口封装（改baseURL即接入后端）
│   │   ├── cart.js         # 购物车逻辑（localStorage + 侧滑抽屉）
│   │   ├── auth.js         # 登录/注册/路由守卫
│   │   ├── animations.js   # 滚动动画/计数器/导航栏
│   │   └── app.js          # 产品渲染/筛选/详情页/表单
│   ├── images/products/    # 72张本地产品图片
│   └── icons/              # (空，SVG内联在HTML中)
├── data/
│   └── products.json       # 103个产品（77KB）
├── scraper/
│   ├── scrape_products.py  # 初始产品数据生成
│   ├── scrape_shopify_api.py # Shopify /products.json 抓取
│   ├── final_scraper.py    # 最终版爬虫（824个Shopify产品）
│   ├── dedupe_v2.py        # 去重脚本（MD5哈希比对）
│   ├── fill_bird_feeding.py # 补充删除产品的图片
│   └── check_status.py     # 状态检查脚本
└── AGENTS.md               # 本文件
```

## 配色系统

```css
--forest: #1a3a2e;        /* 主品牌色 — 深森林绿 */
--forest-light: #2d5a47;
--sage: #7a9e6e;           /* 次级绿色 */
--sage-mist: #a8b5a0;
--earth: #8b6f47;          /* 大地棕 */
--copper: #b87333;         /* 铜色 — CTA/高光 */
--copper-light: #d49560;
--cream: #f5f0e6;          /* 骨白 — 背景 */
--bone: #ebe6dc;           /* 内容区底色 */
--linen: #e2dccf;
--charcoal: #1a1a1a;       /* 深色section */
--ink: #1a1a1a;            /* 正文文字 */
```

## 首页9屏结构

1. **全屏Hero** — 视差背景 + 鸟飞翅膀扇动动画 + 透明导航栏
2. **四季滚动** — 春夏秋冬自动轮播(5秒) + 季节粒子(花瓣/花粉/落叶/雪花)
3. **鸟类物种策展** — 非对称网格(红雀/蜂鸟/啄木鸟/金雀/蓝鸲)
4. **场景化产品** — 左右分屏交替布局，4个Best Seller
5. **Habitat Builder** — 3步交互工具
6. **社区摄影** — 瀑布流(8张鸟类摄影)
7. **影响力面板** — 深色背景 + 数字递增计数器
8. **教育文章** — 3篇编辑式卡片
9. **Newsletter** — 深色背景 + SVG支付图标

## 后端接口预留 (api.js)

```javascript
const WildHavenAPI = {
  baseURL: '/api/v1',      // ← 改这一行接入后端
  useLocalData: true,       // ← 改为 false 使用真实API
  endpoints: {
    products: '/products',
    product: '/products/{id}',
    categories: '/categories',
    cart: '/cart',
    checkout: '/checkout',
    login: '/auth/login',
    register: '/auth/register',
    user: '/user/profile',
    orders: '/user/orders',
    search: '/search',
    newsletter: '/newsletter/subscribe',
    contact: '/contact',
    reviews: '/products/{id}/reviews'
  }
};
```

当前用 `data/products.json` 渲染。后端ready后：
1. 改 `baseURL` 为真实API地址
2. 设 `useLocalData: false`
3. 所有 `WildHavenAPI.xxx()` 调用自动切换到HTTP请求

## 产品数据结构

```json
{
  "id": "wf001",
  "sku": "WH-WF-001",
  "name": "Crystal Window Bird Feeder",
  "category": "Bird Feeding",
  "categorySlug": "bird-feeding",
  "subcategory": "Window Feeders",
  "subcategorySlug": "window-feeders",
  "price": 39.99,
  "oldPrice": 49.99,
  "rating": 4.8,
  "reviewCount": 342,
  "badge": "Best Seller",
  "images": ["/assets/images/products/WH-WF-001.jpg"],
  "description": "...",
  "specs": {"Material": "Acrylic", "Capacity": "2 cups"},
  "variants": {"label": "Color", "options": ["Clear", "Tinted"]}
}
```

## 产品图片说明

- **来源:** 真实鸟用品商店 Shopify CDN
  - birdschoice.com (250产品)
  - duncraft.com (250产品)
  - store.bromebirdcare.com (44产品)
  - thebirdhousechick.com (250产品)
- **去重:** MD5哈希比对，零内容重复
- **本地文件:** 72张在 `assets/images/products/`
- **CDN直链:** 80张直接引用 `cdn.shopify.com`
- **无占位图:** 0个Picsum/Unsplash风景图/SVG占位

## 政策合规

- **公司:** WildHaven LLC, Denver, Colorado 80202
- **退换货:** 7天（非30天）
- **隐私:** CCPA + Colorado Privacy Act 双合规 + Do Not Sell 链接
- **管辖:** Colorado州法律，Denver County法院
- **无障碍:** ADA + WCAG 2.1 Level AA 合规
- **保修:** 1年标准保修 + 部分产品延长保修(2-3年)
- **支付图标:** Visa/Mastercard/Amex/Discover/PayPal/Apple Pay/Google Pay/Shop Pay — 全部SVG内联
- **政策页数:** 9个（Shipping / Returns / Privacy / Terms / Refund / FAQ / Cookie / Accessibility / Warranty）

## 已知限制

1. **4个产品被删除** — 因无法获得唯一图片（wf002, sp002, sp003, pf002）
2. **部分产品仅1张图** — Shopify源产品只有1张图
3. **部分图片用CDN直链** — 依赖Shopify CDN可用性，如需离线可运行 `scraper/download_cdn_batch.py` 下载
4. **无后端** — 登录/注册/结账用localStorage模拟
5. **评论系统** — 产品详情页已展示示例评论，api.js 已预留 `reviews` 接口，后端接入后替换为真实数据

## 已完成功能

1. **搜索框UI** — 全站导航栏放大镜图标，点击弹出全屏搜索覆盖层，支持实时搜索
2. **产品图片本地化** — 大部分CDN图片已下载到本地 `assets/images/products/`
3. **评论展示** — 产品详情页底部展示客户评论区块（示例数据，后端ready后接 reviews 接口）
4. **产品变体渲染** — app.js 已支持 variants 字段渲染（当前无产品使用变体，代码已就绪）
5. **去重** — MD5哈希比对，零内容重复

## 爬虫脚本使用

```bash
# 重新抓取产品数据
python scraper/scrape_products.py

# 从Shopify商店抓取真实产品图
python scraper/final_scraper.py

# 去重（MD5哈希比对）
python scraper/dedupe_v2.py

# 检查状态
python scraper/check_status.py

# 批量下载CDN图片到本地（分批，避免超时）
python scraper/download_cdn_batch.py 0 10   # 第0-10张
python scraper/download_cdn_batch.py 10 10  # 第10-20张
# ... 以此类推

# 补充删除产品的图片
python scraper/fill_bird_feeding.py
```

## 本地运行

```bash
cd E:\web\web22
python -m http.server 3000
# 访问 http://localhost:3000
```

## 后续工作建议

1. **补充产品图片** — 为4个已删除产品寻找唯一图片后恢复（wf002, sp002, sp003, pf002）
2. **增加SKU** — 目标120-150 SKU，当前103个
3. **后端接入** — 实现 `/api/v1` 接口，改 api.js 的 `baseURL` 和 `useLocalData: false`
4. **评论系统接入** — 实现 `/products/{id}/reviews` 接口，替换示例评论数据
5. **产品变体** — 为需要变体的产品添加 variants 字段，详情页已支持渲染
