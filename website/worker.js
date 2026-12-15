export default {
  fetch(request, env) {
    const url = new URL(request.url);
    if (url.hostname === 'www.skydivecli.com') {
      url.hostname = 'skydivecli.com';
      return Response.redirect(url.href, 301);
    }
    return env.ASSETS.fetch(request);
  }
};
