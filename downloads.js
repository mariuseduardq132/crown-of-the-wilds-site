// GitHub counts installer transfers, including repeat downloads and updates.
if(['http:','https:'].includes(location.protocol)){
 const badge=document.querySelector('#downloadsTotal')

 const key='crown.downloads.v1'
 function display(count){
  badge.textContent=count.toLocaleString('ro-RO')+' descărcări pentru Windows'
 }
 async function refreshDownloads(){
  try{
   const cached=JSON.parse(localStorage.getItem(key))
   if(Number.isSafeInteger(cached?.count)){
    display(cached.count)

   }
  }catch{}
  let count=0
  for(let page=1;;page++){
   const response=await fetch('https://api.github.com/repos/mariuseduardq132/Crown-of-the-Wilds/releases?per_page=100&page='+page,{credentials:'omit',referrerPolicy:'no-referrer',priority:'low'})
   if(!response.ok)return
   const releases=await response.json()
   if(page===1){
    const latest=releases.find(r=>!r.draft&&!r.prerelease)
    const setup=latest?.assets.find(a=>/^Crown-Setup-[0-9.]+-x64\.exe$/.test(a.name))
    if(setup)document.querySelector('.downloads a').href='https://github.com/mariuseduardq132/Crown-of-the-Wilds/releases/download/'+encodeURIComponent(latest.tag_name)+'/'+setup.name
   }
   for(const release of releases)for(const asset of release.assets){
    if(/^Crown-Setup-.*\.exe$/i.test(asset.name))count+=asset.download_count
   }
   if(releases.length<100)break
  }
  display(count)
  localStorage.setItem(key,JSON.stringify({count,time:Date.now()}))
 }
 refreshDownloads().catch(()=>{})
}
