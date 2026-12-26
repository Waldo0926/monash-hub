<script setup lang="ts">
/**
 * What the site keeps about the people who use it, in plain words.
 *
 * Written from what the code actually stores, so it has to change when that
 * does: the User model, the throttle table, the browser's localStorage, the
 * Google sign-in cookie, and the services a request is passed on to (email,
 * the 马莫百科 bot, Google) and the locale cookie. Chinese and English; Japanese and Korean readers
 * get the English text rather than an unreviewed translation.
 */
const { $t } = useNuxtApp()
const { cnReadonly } = useSiteMode()
const { locale } = useLocale()
const zh = computed(() => locale.value === 'zh')

const UPDATED = computed(() => (cnReadonly.value ? '2026-12-24' : '2026-12-27'))
const CONTACT = 'wensx0926@gmail.com'
const BUSINESS_CONTACT = 'XCTadmissions@outlook.com'

useSeoMeta({ title: () => $t('privacy.title') })
</script>

<template>
  <div class="container privacy-page">
    <aside class="blk blk--lime blk--hero privacy-side">
      <h1>{{ $t('privacy.title') }}</h1>
      <p class="blk-note">{{ $t('privacy.updated', { date: UPDATED }) }}</p>
      <p class="side-summary">
        {{
          cnReadonly
            ? (zh ? '本国内站由星创途（厦门）教育咨询有限公司运营（非莫纳什大学官方网站），全程保持纯只读隔离展示。' : 'Operated by Xingchuang (Xiamen) Education Consulting Co., Ltd. as a strictly read-only portal.')
            : (zh ? 'Monash Hub 是学生自建的非官方网站，仅收集提供账号与社区服务所需的最少信息。' : 'Monash Hub is an unofficial student-built portal storing only minimal data for site features.')
        }}
      </p>
      <div class="side-links small">
        <a :href="`mailto:${CONTACT}`" class="mono">{{ CONTACT }}</a>
        <a v-if="cnReadonly" :href="`mailto:${BUSINESS_CONTACT}`" class="mono">{{ BUSINESS_CONTACT }}</a>
        <NuxtLink v-if="cnReadonly" to="/about">{{ zh ? '查看运营主体与合规声明 →' : 'View operator & compliance →' }}</NuxtLink>
      </div>
    </aside>
    <article class="prose">
      <template v-if="cnReadonly && zh">
        <p>Monash Hub国内站（mumguide.cn）由星创途（厦门）教育咨询有限公司运营，是非官方的留学资讯、课程查询与学业规划展示平台，与Monash University无官方隶属关系。以下说明本站点的数据处理与只读安全隔离方式。</p>

        <h2>不收集账号、客户资料与个人发布内容</h2>
        <ul>
          <li>本站点严格保持只读展示模式，已禁用用户注册、账号登录、Google第三方登录、社区发帖评论、课程评分评价、AI互动问答、站内对话机器人及文件/头像上传</li>
          <li>本站点不提供在线下单、在线支付及在线签约，不收集访客邮箱、密码、昵称、真实姓名、学号、手机号，也不提供客户个人申请进度查询</li>
        </ul>

        <h2>仅保存在你浏览器本地的数据</h2>
        <ul>
          <li>选课计划保存在你的浏览器 <code>localStorage</code> 中；点击“检查计划”时会临时发送到服务器核对先修规则，但服务器不保存任何记录</li>
          <li>WAM/GPA 计算器输入的成绩仅在你的浏览器本地计算，不会上传至服务器</li>
          <li>界面语言偏好（<code>mh_locale</code>）和首页默认校区（<code>mh_home_campus</code>）保存在浏览器 Cookie 中，仅用于记住你的展示偏好</li>
        </ul>

        <h2>服务器访问日志与第三方资源</h2>
        <ul>
          <li>服务器仅保留常规 Web 访问日志（包含访问时间、请求路径、状态码、浏览器标识及 IP 地址），仅用于故障排查与基本安全防护。日志不记录网址中 ? 之后的内容，因此不含搜索词。请求出错时，错误日志可能记下完整网址</li>
          <li>本站点不投放广告，不接入第三方统计追踪脚本，也不加载海外字体外链</li>
        </ul>

        <h2>联系我们</h2>
        <p>
          业务与留学咨询请联系 <a :href="`mailto:${BUSINESS_CONTACT}`">{{ BUSINESS_CONTACT }}</a>，资料准确性、版权或隐私说明请联系 <a :href="`mailto:${CONTACT}`">{{ CONTACT }}</a>。更多主体信息见 <NuxtLink to="/about">关于我们</NuxtLink>。
        </p>
      </template>

      <template v-else-if="cnReadonly">
        <p>The China mainland edition of Monash Hub (mumguide.cn) is operated by Xingchuang (Xiamen) Education Consulting Co., Ltd. as an independent, unofficial study information and consulting showcase portal, not affiliated with Monash University.</p>

        <h2>No accounts, uploads, transactions or client tracking</h2>
        <ul>
          <li>This edition is strictly read-only: account registration, sign-in, third-party login, community posting, unit reviews, AI Q&amp;A, chatbots and file/avatar uploads are disabled.</li>
          <li>Online ordering, payment, contract signing, client personal data collection and individual application progress tracking are not hosted on this site.</li>
        </ul>

        <h2>Data stored only in your browser</h2>
        <ul>
          <li>Study plans stay in your browser's <code>localStorage</code>. Checking a plan sends unit codes to the server to validate Handbook rules without storing them.</li>
          <li>WAM/GPA marks are calculated entirely in your browser and are never uploaded.</li>
          <li>Your language choice (<code>mh_locale</code>) and preferred campus (<code>mh_home_campus</code>) are stored in browser cookies purely to remember your display settings.</li>
        </ul>

        <h2>Server logs and third-party requests</h2>
        <ul>
          <li>The web server keeps standard access logs (timestamp, path, status code, browser and IP address) solely for troubleshooting and abuse protection. Everything after ? in an address is left out, so search terms are not in them. If a request fails, the error log may contain its full address.</li>
          <li>This edition uses no advertising, no third-party analytics trackers and no external webfont CDNs.</li>
        </ul>

        <h2>Contact</h2>
        <p>
          For consulting enquiries email <a :href="`mailto:${BUSINESS_CONTACT}`">{{ BUSINESS_CONTACT }}</a>; for data accuracy, copyright or privacy questions email <a :href="`mailto:${CONTACT}`">{{ CONTACT }}</a>. See <NuxtLink to="/about">About us</NuxtLink> for operator details.
        </p>
      </template>

      <template v-else-if="zh">
        <p>Monash Hub是学生做的非官方网站，不隶属于Monash University。这里说明网站保存了你的哪些信息、用来做什么</p>

        <h2>账号</h2>
        <ul>
          <li>注册时只收集邮箱、昵称和密码。密码只保存bcrypt哈希，任何人都看不到原文</li>
          <li>你可以选择上传头像、填写个人简介</li>
          <li>网站会记录账号的创建时间和最近一次登录时间</li>
          <li>不收集真实姓名、学号或电话</li>
        </ul>

        <h2>使用Google登录</h2>
        <ul>
          <li>只向Google请求openid、email和profile，用来读取你的邮箱、邮箱是否已验证，以及显示名称</li>
          <li>邮箱用来找到或创建你的账号；显示名称只在第一次登录时用来生成昵称，之后可以自己改</li>
          <li>登录网站时不读取你的Gmail、云端硬盘、联系人或其他Google数据，也不保存Google的访问令牌</li>
          <li>登录过程中会设置一个10分钟有效的cookie，用来确认回调来自发起登录的同一个浏览器，登录结束即删除</li>
        </ul>

        <h2 id="app-mail">马莫百科App里的学校邮箱</h2>
        <ul>
          <li>这个功能只在安卓App里有，连不连由你决定。在Google的页面上授权，只请求gmail.readonly，只能读邮件，不能发信、删信或修改</li>
          <li>只用来在App里显示你的收件箱和邮件文字。邮件从Google直接到你的手机，不经过我们的服务器，看完不保存</li>
          <li>手机里只记下你连接的邮箱地址，授权由手机上的Google Play服务保管</li>
          <li>邮件内容不会给任何人看，不放进提问，不用于广告，也不用来训练AI</li>
          <li>在App里点「断开」会取消授权并删除这条记录，也可以在<a href="https://myaccount.google.com/connections" target="_blank" rel="noopener">Google账号的连接页面</a>取消</li>
          <li>App使用从Google接口得到的信息时，遵守<a href="https://developers.google.com/terms/api-services-user-data-policy" target="_blank" rel="noopener">Google API Services User Data Policy</a>，包括Limited Use的要求</li>
        </ul>

        <h2>你发布的内容</h2>
        <ul>
          <li>社区帖子、回答和课程评分会公开显示，并标注你的昵称</li>
          <li>未登录也可以评分：浏览器会生成一个随机标识，用来让你之后修改或删除自己的评分</li>
          <li>有人回答你的帖子时，网站会给你生成站内通知</li>
        </ul>

        <h2>邮件</h2>
        <p>注册和重置密码时，验证码通过邮件发送服务送到你的邮箱。验证码只保存哈希，过期后失效</p>

        <h2>防滥用记录</h2>
        <p>为了限制猜密码和刷请求，网站会短时间记录登录失败、索取验证码、举报和评分的次数，按邮箱或网络地址计数，过期后自动清理</p>

        <h2>访问日志</h2>
        <p>服务器访问日志记录时间、请求路径、状态码、浏览器标识和网络地址，用来排查故障、防止滥用和统计每天的访问人数，保留约两周。统计结果只有每天的总数，不含网络地址。日志不记录网址中 ? 之后的内容，所以不含搜索词。请求出错时，错误日志可能记下完整网址</p>

        <h2>搜索统计</h2>
        <p>对于不含个人信息和长问句的简短搜索关键词（包括无结果的主题关键词），网站仅按天汇总搜索次数，用于改善官方页面覆盖与首页热门搜索，不保存账号、网络地址或个人提问内容</p>

        <h2>提问面板</h2>
        <p>你在提问面板输入的问题会同时发给马莫百科的微信机器人，用来补充回答。随问题一起发送的只有浏览器生成的随机标识，不包括你的账号信息</p>

        <h2>存在你浏览器里的数据</h2>
        <ul>
          <li>登录状态（会话令牌）保存在浏览器的localStorage里，退出登录即清除</li>
          <li>选课计划只保存在你的浏览器里；检查计划时会发给服务器核对，但不保存</li>
          <li>“我的Monash”里的课表、作业和成绩只保存在你的浏览器里，不会发到服务器。日历文件存在localStorage，浏览器扩展读到的内容存在扩展自己的空间，两样都可以在那一页清空</li>
          <li>界面语言保存在一个名为mh_locale的cookie里</li>
          <li>网站不使用广告或第三方统计追踪</li>
        </ul>

        <h2 id="extension">浏览器扩展（马莫百科学习同步）</h2>
        <ul>
          <li>读什么：Allocate+里选的课、上课时间、教室和老师；Moodle里的课程、作业、截止时间、提交状态和分数；WES里每门课的成绩、WAM和GPA</li>
          <li>什么时候读：你看过说明并同意，再点登录以后才读，只读那一次打开的学校网页</li>
          <li>用来做什么：只用来在“我的Monash”和首页显示给你自己看</li>
          <li>存在哪里：存在你的浏览器里，直到你点清空或删掉扩展。不会发到我们的服务器，也不会给任何人</li>
          <li>不读也不保存学校密码。读取时会用到学校网页自己的临时会话标识，只发回给学校，不保存</li>
        </ul>
        <p>扩展对用户数据的使用遵守Chrome应用商店的用户数据政策，包括其中的有限使用要求（Limited Use）</p>

        <h2>我们不会做的事</h2>
        <p>不出售、不出租你的个人信息，也不用于广告</p>

        <h2>删除账号与联系</h2>
        <p>
          想删除账号或导出数据，或对本政策有疑问，请发邮件到
          <a :href="`mailto:${CONTACT}`">{{ CONTACT }}</a>
        </p>
      </template>

      <template v-else>
        <p>Monash Hub is an unofficial site made by students and is not affiliated with Monash University. This page says what it keeps about you and why.</p>

        <h2>Your account</h2>
        <ul>
          <li>Signing up asks for an email address, a nickname and a password. Only a bcrypt hash of the password is stored; nobody can read the password itself.</li>
          <li>You can choose to add a profile picture and a short bio.</li>
          <li>The site records when the account was created and when it last signed in.</li>
          <li>No real name, student ID or phone number is collected.</li>
        </ul>

        <h2>Signing in with Google</h2>
        <ul>
          <li>Only the openid, email and profile scopes are requested, to read your email address, whether Google has verified it, and your display name.</li>
          <li>The email address finds or creates your account. The display name is used once, to suggest a nickname you can change later.</li>
          <li>Signing in to the website reads nothing else from your Google account (no Gmail, Drive or contacts), and no Google access token is kept.</li>
          <li>A cookie lasting at most ten minutes confirms that the sign-in finishes in the browser that started it, and is deleted when it does.</li>
        </ul>

        <h2 id="app-mail">School mail in the 马莫百科 app</h2>
        <ul>
          <li>Only the Android app has this, and connecting is up to you. You give access on Google's own page. The app asks for gmail.readonly only, so it can read mail but not send, delete or change it.</li>
          <li>It is used only to show your inbox and the text of a message in the app. Mail goes from Google straight to your phone, never through our server, and is not saved after you read it.</li>
          <li>The phone remembers only which address you connected. Google Play services on the phone looks after the access itself.</li>
          <li>Nobody else gets to read your mail. It is not sent to the Ask feature, not used for ads and not used to train AI.</li>
          <li>Disconnecting in the app cancels the access and deletes that record. You can also cancel it on <a href="https://myaccount.google.com/connections" target="_blank" rel="noopener">your Google Account's connections page</a>.</li>
          <li>The app's use of information received from Google APIs will adhere to the <a href="https://developers.google.com/terms/api-services-user-data-policy" target="_blank" rel="noopener">Google API Services User Data Policy</a>, including the Limited Use requirements.</li>
        </ul>

        <h2>What you post</h2>
        <ul>
          <li>Community posts, answers and unit ratings are public and shown with your nickname.</li>
          <li>You can rate without an account: your browser makes up a random key so you can edit or remove that rating later.</li>
          <li>When someone answers your post, the site creates a notification for you.</li>
        </ul>

        <h2>Email</h2>
        <p>Codes for signing up and resetting a password are sent to your address through an email delivery service. Only a hash of each code is stored, and codes expire.</p>

        <h2>Abuse protection</h2>
        <p>To limit password guessing and request floods, the site briefly counts failed sign-ins, code requests, reports and ratings by email address or network address, and deletes the counts when they expire.</p>

        <h2>Access logs</h2>
        <p>The web server's access log records the time, path, status code, browser and network address of each request. It is used for troubleshooting, to stop abuse and to count daily visitors, and is kept for about two weeks. The counts are daily totals and contain no addresses. Everything after ? in an address is left out, so search terms are not in the log. If a request fails, the error log may contain its full address.</p>

        <h2>Search statistics</h2>
        <p>Short, non-personal search keywords (including zero-result topic terms) are counted only as daily aggregates to guide official guide coverage and home-page trending topics, with no account, network address, or full-sentence history stored.</p>

        <h2>The Ask panel</h2>
        <p>A question typed into the Ask panel is also sent to the 马莫百科 WeChat bot to add to the answer, together with a random key your browser makes up. Your account details are not sent.</p>

        <h2>Stored in your browser</h2>
        <ul>
          <li>Your signed-in session token is kept in the browser's localStorage and cleared when you sign out.</li>
          <li>Study plans are kept only in your browser. Checking a plan sends it to the server, which does not store it.</li>
          <li>Classes, assignments and marks under My study stay in your browser and are never sent to the server. A calendar file is kept in localStorage, and what the browser extension reads is kept in the extension's own storage. Both can be cleared on that page.</li>
          <li>Your interface language is kept in a cookie called mh_locale.</li>
          <li>The site uses no advertising or third-party analytics trackers.</li>
        </ul>

        <h2 id="extension">Browser extension (Mamo study sync)</h2>
        <ul>
          <li>What it reads: units, class times, rooms and teachers on Allocate+; units, assignments, due dates, submission status and marks on Moodle; unit results, WAM and GPA on WES.</li>
          <li>When: only after you have read what it does, agreed, and pressed Sign in, and only on the school page opened by that press.</li>
          <li>What for: only to show it to you on My study and the home page.</li>
          <li>Where it is kept: in your browser, until you clear it on that page or remove the extension. It is not sent to our server and not shared with anyone.</li>
          <li>It does not read or keep your school password. While reading, it uses the school page's own temporary session value, which goes back to the school only and is not kept.</li>
        </ul>
        <p>The extension's use of user data complies with the Chrome Web Store User Data Policy, including the Limited Use requirements.</p>

        <h2>What we do not do</h2>
        <p>Your personal information is not sold, rented or used for advertising.</p>

        <h2>Deleting your account and contact</h2>
        <p>
          To delete your account, get a copy of your data, or ask about this policy, email
          <a :href="`mailto:${CONTACT}`">{{ CONTACT }}</a>.
        </p>
      </template>
    </article>
  </div>
</template>

<style scoped>
.privacy-page { display: grid; grid-template-columns: 320px minmax(0, 1fr); gap: 36px; align-items: start; padding-bottom: var(--s7); }
.privacy-side { position: sticky; top: calc(var(--header-h) + var(--s4)); }
.privacy-side h1 { margin: 0 0 6px; font-size: 1.875rem; }
.side-summary { margin: 14px 0; line-height: 1.7; }
.side-links { display: grid; overflow-wrap: anywhere; }
.side-links a { display: inline-flex; align-items: center; min-height: 40px; color: var(--text); font-weight: 600; text-decoration: underline; text-underline-offset: 3px; }
.prose { max-width: 760px; }
.prose h2 { margin: 30px 0 10px; font-size: 1.25rem; }
.prose ul { display: grid; gap: var(--s2); padding-left: 1.2em; }
.prose p, .prose li { line-height: 1.8; }
@media (max-width: 900px) {
  .privacy-page { grid-template-columns: minmax(0, 1fr); gap: 20px; }
  .privacy-side { position: static; }
}
</style>
