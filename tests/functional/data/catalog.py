"""Bilingual topic catalog for generated functional-test data."""

from typing import Final

CATEGORY_QUOTAS: Final[dict[str, int]] = {
    "astronomy": 42,
    "geography": 42,
    "people": 42,
    "history": 42,
    "scenery": 42,
    "attractions": 41,
    "universities": 42,
    "nature": 42,
    "animals": 42,
    "plants": 41,
    "time": 41,
    "computers": 41,
}

_RAW_TOPICS: Final[dict[str, str]] = {
    "astronomy": """
太阳|Sun
月亮|Moon
地球|Earth
水星|Mercury
金星|Venus
火星|Mars
木星|Jupiter
土星|Saturn
天王星|Uranus
海王星|Neptune
冥王星|Pluto
谷神星|Ceres
哈雷彗星|Halley's Comet
北极星|Polaris
织女星|Vega
天狼星|Sirius
参宿四|Betelgeuse
猎户座|Orion
大熊座|Ursa Major
小熊座|Ursa Minor
仙后座|Cassiopeia
天蝎座|Scorpius
银河系|Milky Way
仙女座星系|Andromeda Galaxy
三角座星系|Triangulum Galaxy
黑洞|Black Hole
中子星|Neutron Star
脉冲星|Pulsar
超新星|Supernova
星云|Nebula
猎户座星云|Orion Nebula
哈勃空间望远镜|Hubble Space Telescope
詹姆斯·韦布空间望远镜|James Webb Space Telescope
国际空间站|International Space Station
阿波罗11号|Apollo 11
旅行者1号|Voyager 1
卡西尼号|Cassini
朱诺号|Juno
神舟飞船|Shenzhou
天问一号|Tianwen-1
日食|Solar Eclipse
流星雨|Meteor Shower
""",
    "geography": """
长江|Yangtze River
黄河|Yellow River
尼罗河|Nile
亚马逊河|Amazon River
密西西比河|Mississippi River
多瑙河|Danube
恒河|Ganges
湄公河|Mekong
伏尔加河|Volga
刚果河|Congo River
喜马拉雅山|Himalayas
珠穆朗玛峰|Mount Everest
乔戈里峰|K2
阿尔卑斯山|Alps
安第斯山|Andes
落基山|Rocky Mountains
乞力马扎罗山|Kilimanjaro
富士山|Mount Fuji
泰山|Mount Tai
黄山|Mount Huangshan
撒哈拉沙漠|Sahara
戈壁沙漠|Gobi
塔克拉玛干沙漠|Taklamakan
南极洲|Antarctica
格陵兰|Greenland
大堡礁|Great Barrier Reef
东非大裂谷|Great Rift Valley
马里亚纳海沟|Mariana Trench
青藏高原|Qinghai-Tibet Plateau
巴西高原|Brazilian Highlands
五大湖|Great Lakes
贝加尔湖|Lake Baikal
维多利亚湖|Lake Victoria
咸海|Aral Sea
死海|Dead Sea
鄱阳湖|Poyang Lake
洞庭湖|Dongting Lake
太平洋|Pacific Ocean
大西洋|Atlantic Ocean
印度洋|Indian Ocean
北冰洋|Arctic Ocean
巴拿马运河|Panama Canal
""",
    "people": """
孔子|Confucius
老子|Laozi
墨子|Mozi
庄子|Zhuangzi
孟子|Mencius
秦始皇|Qin Shi Huang
汉武帝|Emperor Wu of Han
唐太宗|Emperor Taizong of Tang
武则天|Wu Zetian
李白|Li Bai
杜甫|Du Fu
苏轼|Su Shi
李清照|Li Qingzhao
司马迁|Sima Qian
张衡|Zhang Heng
蔡伦|Cai Lun
毕昇|Bi Sheng
沈括|Shen Kuo
李时珍|Li Shizhen
郑和|Zheng He
孙中山|Sun Yat-sen
鲁迅|Lu Xun
钱学森|Qian Xueshen
袁隆平|Yuan Longping
屠呦呦|Tu Youyou
苏格拉底|Socrates
柏拉图|Plato
亚里士多德|Aristotle
亚历山大大帝|Alexander the Great
阿基米德|Archimedes
凯撒|Julius Caesar
达·芬奇|Leonardo da Vinci
米开朗琪罗|Michelangelo
莎士比亚|William Shakespeare
牛顿|Isaac Newton
达尔文|Charles Darwin
爱因斯坦|Albert Einstein
居里夫人|Marie Curie
贝多芬|Ludwig van Beethoven
莫扎特|Wolfgang Amadeus Mozart
泰戈尔|Rabindranath Tagore
海伦·凯勒|Helen Keller
""",
    "history": """
夏朝|Xia Dynasty
商朝|Shang Dynasty
周朝|Zhou Dynasty
秦朝|Qin Dynasty
汉朝|Han Dynasty
唐朝|Tang Dynasty
宋朝|Song Dynasty
元朝|Yuan Dynasty
明朝|Ming Dynasty
清朝|Qing Dynasty
丝绸之路|Silk Road
郑和下西洋|Zheng He's Voyages
文艺复兴|Renaissance
工业革命|Industrial Revolution
法国大革命|French Revolution
美国独立|American Revolution
南北战争|American Civil War
第一次世界大战|World War I
第二次世界大战|World War II
古埃及文明|Ancient Egyptian Civilization
两河流域文明|Mesopotamian Civilization
印度河文明|Indus Valley Civilization
古希腊文明|Ancient Greek Civilization
古罗马文明|Ancient Roman Civilization
玛雅文明|Maya Civilization
阿兹特克文明|Aztec Civilization
印加文明|Inca Civilization
拜占庭帝国|Byzantine Empire
奥斯曼帝国|Ottoman Empire
蒙古帝国|Mongol Empire
大英帝国|British Empire
长城|Great Wall
京杭大运河|Grand Canal
秦始皇陵|Mausoleum of the First Qin Emperor
庞贝古城|Pompeii
吴哥窟|Angkor Wat
印刷术|Printing
指南针|Compass
火药|Gunpowder
造纸术|Papermaking
铁路|Railways
阿波罗登月|Apollo Moon Landing
""",
    "scenery": """
桂林山水|Guilin Scenery
黄山云海|Huangshan Sea of Clouds
庐山瀑布|Lushan Waterfalls
泰山日出|Mount Tai Sunrise
华山险峰|Huashan Cliffs
峨眉山|Mount Emei
青城山|Mount Qingcheng
武当山|Wudang Mountains
武夷山|Wuyi Mountains
张家界|Zhangjiajie
九寨沟|Jiuzhaigou
黄龙|Huanglong
喀纳斯|Kanas
呼伦贝尔草原|Hulunbuir Grassland
若尔盖湿地|Zoige Wetland
青海湖|Qinghai Lake
纳木错|Lake Namtso
羊卓雍措|Yamdrok Lake
长白山天池|Tianchi Lake
五大连池|Wudalianchi
镜泊湖|Jingpo Lake
杭州西湖|West Lake
苏州园林|Suzhou Gardens
扬州瘦桥|Slender West Lake
大理洱海|Erhai Lake
丽江古城|Lijiang Old Town
香格里拉|Shangri-La
元阳梯田|Yuanyang Terraces
龙脊梯田|Longji Terraces
霞浦滩涂|Xiapu Mudflats
张掖丹霞|Zhangye Danxia
雅鲁藏布大峡谷|Yarlung Tsangpo Gorge
神农架|Shennongjia
可可西里|Hoh Xil
塔里木胡杨|Tarim Populus
大兴安岭|Greater Khingan
小兴安岭|Lesser Khingan
长白山|Changbai Mountains
天山|Tianshan
阿尔泰山|Altai Mountains
祁连山|Qilian Mountains
昆仑山|Kunlun Mountains
""",
    "attractions": """
故宫|Forbidden City
天坛|Temple of Heaven
颐和园|Summer Palace
圆明园|Yuanmingyuan
八达岭长城|Badaling Great Wall
慕田峪长城|Mutianyu Great Wall
兵马俑|Terracotta Army
大雁塔|Giant Wild Goose Pagoda
小雁塔|Small Wild Goose Pagoda
龙门石窟|Longmen Grottoes
云冈石窟|Yungang Grottoes
莫高窟|Mogao Caves
布达拉宫|Potala Palace
大昭寺|Jokhang Temple
乐山大佛|Leshan Giant Buddha
武当山金顶|Wudang Mountain Golden Summit
少林寺|Shaolin Temple
白马寺|White Horse Temple
寒山寺|Hanshan Temple
灵隐寺|Lingyin Temple
夫子庙|Confucius Temple
黄鹤楼|Yellow Crane Tower
岳阳楼|Yueyang Tower
滕王阁|Tengwang Pavilion
雷峰塔|Leifeng Pagoda
六和塔|Liuhe Pagoda
应县木塔|Yingxian Wooden Pagoda
悬空寺|Hanging Temple
平遥古城|Pingyao Ancient City
凤凰古城|Fenghuang Ancient City
皖南古村落|Ancient Villages in Southern Anhui
开平碉楼|Kaiping Diaolou
福建土楼|Fujian Tulou
明十三陵|Ming Tombs
中山陵|Sun Yat-sen Mausoleum
上海外滩|Shanghai Bund
东方明珠|Oriental Pearl Tower
上海中心|Shanghai Tower
广州塔|Canton Tower
埃菲尔铁塔|Eiffel Tower
自由女神像|Statue of Liberty
大本钟|Big Ben
罗马斗兽场|Colosseum
泰姬陵|Taj Mahal
悉尼歌剧院|Sydney Opera House
""",
    "universities": """
北京大学|Peking University
清华大学|Tsinghua University
复旦大学|Fudan University
上海交通大学|Shanghai Jiao Tong University
浙江大学|Zhejiang University
南京大学|Nanjing University
武汉大学|Wuhan University
四川大学|Sichuan University
中山大学|Sun Yat-sen University
哈尔滨工业大学|Harbin Institute of Technology
西安交通大学|Xi'an Jiaotong University
同济大学|Tongji University
南开大学|Nankai University
天津大学|Tianjin University
厦门大学|Xiamen University
山东大学|Shandong University
吉林大学|Jilin University
中国科学技术大学|University of Science and Technology of China
中国人民大学|Renmin University of China
北京师范大学|Beijing Normal University
东南大学|Southeast University
华中科技大学|Huazhong University of Science and Technology
中南大学|Central South University
华南理工大学|South China University of Technology
大连理工大学|Dalian University of Technology
重庆大学|Chongqing University
兰州大学|Lanzhou University
云南大学|Yunnan University
香港大学|University of Hong Kong
台湾大学|National Taiwan University
牛津大学|University of Oxford
剑桥大学|University of Cambridge
哈佛大学|Harvard University
耶鲁大学|Yale University
普林斯顿大学|Princeton University
斯坦福大学|Stanford University
麻省理工学院|Massachusetts Institute of Technology
加州理工学院|California Institute of Technology
芝加哥大学|University of Chicago
东京大学|University of Tokyo
京都大学|Kyoto University
新加坡国立大学|National University of Singapore
""",
    "nature": """
森林|Forest
热带雨林|Tropical Rainforest
温带雨林|Temperate Rainforest
红树林|Mangrove
草原|Grassland
稀树草原|Savanna
苔原|Tundra
沙漠|Desert
湿地|Wetland
沼泽|Marsh
河流|River
湖泊|Lake
海洋|Ocean
珊瑚礁|Coral Reef
潮汐|Tide
洋流|Ocean Current
水循环|Water Cycle
碳循环|Carbon Cycle
氮循环|Nitrogen Cycle
光合作用|Photosynthesis
呼吸作用|Respiration
分解作用|Decomposition
食物链|Food Chain
食物网|Food Web
生态系统|Ecosystem
生物多样性|Biodiversity
进化|Evolution
自然选择|Natural Selection
适应|Adaptation
迁徙|Migration
冬眠|Hibernation
共生|Symbiosis
捕食|Predation
竞争|Competition
火山|Volcano
地震|Earthquake
台风|Typhoon
龙卷风|Tornado
闪电|Lightning
雷声|Thunder
雾|Fog
露|Dew
""",
    "animals": """
大熊猫|Giant Panda
老虎|Tiger
狮子|Lion
大象|Elephant
长颈鹿|Giraffe
斑马|Zebra
犀牛|Rhinoceros
河马|Hippopotamus
袋鼠|Kangaroo
考拉|Koala
企鹅|Penguin
北极熊|Polar Bear
棕熊|Brown Bear
狼|Wolf
狐狸|Fox
兔子|Rabbit
松鼠|Squirrel
刺猬|Hedgehog
蝙蝠|Bat
海豚|Dolphin
鲸|Whale
鲨鱼|Shark
章鱼|Octopus
海龟|Sea Turtle
海马|Seahorse
水母|Jellyfish
螃蟹|Crab
龙虾|Lobster
鹰|Eagle
猫头鹰|Owl
孔雀|Peacock
鸵鸟|Ostrich
火烈鸟|Flamingo
蝴蝶|Butterfly
蜜蜂|Bee
蚂蚁|Ant
蜻蜓|Dragonfly
螳螂|Mantis
蜗牛|Snail
鳄鱼|Crocodile
蛇|Snake
变色龙|Chameleon
""",
    "plants": """
松树|Pine
杉木|Cedar
银杏|Ginkgo
枫树|Maple
橡树|Oak
桦树|Birch
柳树|Willow
杨树|Poplar
榕树|Banyan
樟树|Camphor
桂花|Osmanthus
梅花|Plum Blossom
兰花|Orchid
菊花|Chrysanthemum
荷花|Lotus
牡丹|Peony
玫瑰|Rose
向日葵|Sunflower
水稻|Rice
小麦|Wheat
玉米|Maize
高粱|Sorghum
大麦|Barley
土豆|Potato
红薯|Sweet Potato
番茄|Tomato
辣椒|Chili Pepper
黄瓜|Cucumber
南瓜|Pumpkin
西瓜|Watermelon
苹果|Apple
香蕉|Banana
橙子|Orange
葡萄|Grape
茶|Tea
咖啡|Coffee
可可|Cocoa
棉花|Cotton
亚麻|Flax
竹子|Bamboo
仙人掌|Cactus
""",
    "time": """
秒|Second
分|Minute
小时|Hour
日|Day
周|Week
月|Month
年|Year
世纪|Century
千年|Millennium
纪元|Era
历法|Calendar
公历|Gregorian Calendar
农历|Chinese Calendar
闰年|Leap Year
闰月|Leap Month
春分|Spring Equinox
夏至|Summer Solstice
秋分|Autumn Equinox
冬至|Winter Solstice
春节|Spring Festival
中秋|Mid-Autumn Festival
端午|Dragon Boat Festival
清明|Qingming Festival
时钟|Clock
日晷|Sundial
沙漏|Hourglass
水钟|Water Clock
机械钟|Mechanical Clock
石英钟|Quartz Clock
原子钟|Atomic Clock
时区|Time Zone
协调世界时|Coordinated Universal Time
格林尼治标准时间|Greenwich Mean Time
夏令时|Daylight Saving Time
时间戳|Timestamp
周期|Cycle
频率|Frequency
节奏|Rhythm
时钟同步|Clock Synchronization
计时|Chronometry
Unix 时间|Unix Time
""",
    "computers": """
计算机|Computer
中央处理器|Central Processing Unit
内存|Memory
硬盘|Hard Disk
固态硬盘|Solid State Drive
主板|Motherboard
显卡|Graphics Processing Unit
键盘|Keyboard
鼠标|Mouse
显示器|Monitor
操作系统|Operating System
Linux|Linux
Windows|Windows
macOS|macOS
编译器|Compiler
解释器|Interpreter
算法|Algorithm
数据结构|Data Structure
数据库|Database
网络|Network
互联网|Internet
云计算|Cloud Computing
人工智能|Artificial Intelligence
机器学习|Machine Learning
深度学习|Deep Learning
神经网络|Neural Network
大语言模型|Large Language Model
词元|Token
编程语言|Programming Language
Python|Python
Java|Java
C|C
Rust|Rust
软件工程|Software Engineering
版本控制|Version Control
Git|Git
开源|Open Source
网络安全|Cybersecurity
加密|Encryption
区块链|Blockchain
量子计算|Quantum Computing
""",
}


def _parse_topics(raw: str) -> tuple[tuple[str, str], ...]:
    topics: list[tuple[str, str]] = []
    for line in raw.strip().splitlines():
        zh, en = (part.strip() for part in line.split("|", 1))
        topics.append((zh, en))
    return tuple(topics)


TOPICS: Final[dict[str, tuple[tuple[str, str], ...]]] = {
    category: _parse_topics(raw) for category, raw in _RAW_TOPICS.items()
}


def validate_catalog() -> None:
    """Ensure the catalog can satisfy every configured category quota."""

    for category, quota in CATEGORY_QUOTAS.items():
        topics = TOPICS[category]
        if len(topics) < quota:
            raise ValueError(f"{category} has {len(topics)} topics, but {quota} are required")
        if len(set(topics)) != len(topics):
            raise ValueError(f"{category} contains duplicate topics")


__all__ = ["CATEGORY_QUOTAS", "TOPICS", "validate_catalog"]
