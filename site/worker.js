// 前のアドレス（seventh-well.com/notecue/…）に来た人を、新しいアドレスの同じページへ送る。
// 公開中のアプリと App Store が前のアドレスを使っているので、消さない。
export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.hostname === "seventh-well.com") {
      const path = url.pathname.replace(/^\/notecue(?=\/|$)/, "") || "/";
      return Response.redirect("https://notecue.seventh-well.com" + path + url.search, 301);
    }
    return env.ASSETS.fetch(request);
  },
};
